"""
AI assistant tests (UC-15 to UC-18, CN-16 to CN-19).

Gemini is never called. grocerly/settings_test.py blanks GEMINI_API_KEY, and the
tests that need answers replace the Gemini model with a MagicMock whose replies
are scripted with gemini_reply().
"""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import google.generativeai as genai
import pytest
from django.urls import reverse
from django.utils import translation
from google.api_core.exceptions import DeadlineExceeded, ServiceUnavailable
from google.generativeai import protos

from core.models import Category, Product
from store_api import views

pytestmark = pytest.mark.django_db


class ToolCallReply:
    """A Gemini answer that is only a tool call. Like the real response, it has
    no text: reading .text raises, which is how L-30 reached the customer."""

    def __init__(self, function_call):
        self.parts = [SimpleNamespace(function_call=function_call)]

    @property
    def text(self):
        raise ValueError("The response has no text, only a function call")


def gemini_reply(text="", tool=None, **tool_args):
    """One Gemini answer: plain text, or a request to call one of our tools."""
    if tool:
        return ToolCallReply(SimpleNamespace(name=tool, args=tool_args))
    return SimpleNamespace(parts=[SimpleNamespace(function_call=None)], text=text)


@pytest.fixture
def gemini_chat(monkeypatch):
    """Swap every Gemini model for one mock and return its chat session.
    A test sets chat.send_message.side_effect to the answers Gemini gives, in order.
    All models share the mock, so a fallback to the next model (D-060) keeps
    reading the same scripted answers."""
    chat = MagicMock()
    model = MagicMock()
    model.start_chat.return_value = chat
    monkeypatch.setattr(views, "models", {name: model for name in views.GEMINI_MODELS})
    monkeypatch.setattr(views, "api_key", "fake-key-for-tests")
    return chat


def ask(client, message, history=None, language=None):
    data = {"message": message, "history": history or []}
    if language:
        data["language"] = language
    return client.post(reverse("store_api:api-chat"), data, content_type="application/json")


# ---------- search_products tool (UC-16) ----------


def test_search_tool_returns_only_products_in_stock(product):
    Product.objects.create(
        title="Cà rốt baby", price=Decimal("40000.00"), stock_count=0, product_status="published"
    )

    results = views.search_products("cà rốt")

    assert [r["title"] for r in results] == [product.title]


def test_search_tool_needs_every_word_of_the_query(product):
    results = views.search_products("cà chua")  # "cà" matches "Cà rốt", "chua" does not

    assert results == [{"message": "No matching products found."}]


def test_search_tool_tells_gemini_to_search_in_vietnamese():
    # L-31: titles are Vietnamese and the search matches words, so "watermelon"
    # found nothing. Gemini reads the docstring as the tool description; whether
    # it then translates can only be checked against the real Gemini.
    assert "Product titles are in Vietnamese" in views.search_products.__doc__


def test_search_tool_tells_gemini_to_leave_out_general_words():
    # L-42, D-049: Gemini searched "thịt bò" and missed "Đùi bò 150g", because the
    # search needs every word. Like L-31, only the description Gemini reads can be
    # checked here; whether Gemini follows it is measured with the real Gemini.
    assert "leave out general words" in views.search_products.__doc__


def test_search_tool_finds_nothing_for_an_english_name(product):
    # The search itself does not translate: the query has to arrive in Vietnamese.
    assert views.search_products("carrot") == [{"message": "No matching products found."}]


def test_search_tool_returns_at_most_five_products(db):
    for i in range(6):
        Product.objects.create(
            title=f"Táo Fuji {i}", price=Decimal("50000.00"), stock_count=5, product_status="published"
        )

    assert len(views.search_products("táo")) == 5


def test_search_tool_does_not_return_product_hidden_from_store(product):
    product.product_status = "disabled"  # hidden from every store page (FR-A-02)
    product.save()

    results = views.search_products("cà rốt")

    assert results == [{"message": "No matching products found."}]


def test_search_tool_does_not_return_deleted_product(product):
    product.delete()  # L-28

    assert views.search_products("cà rốt") == [{"message": "No matching products found."}]


# ---------- search by category name (L-83, AC-16.3) ----------


@pytest.fixture
def watermelon(db):
    """The only fruit on the host when L-83 was found: its title has no "trái cây"."""
    fruit = Category.objects.create(title="Trái cây")
    return Product.objects.create(
        title="Dưa hấu đỏ", category=fruit, price=Decimal("45000.00"), stock_count=15,
        product_status="published",
    )


def test_search_tool_finds_products_of_a_category_when_no_title_matches(watermelon):
    # "Shop có trái cây gì?": no title holds "trái cây", the category name does.
    results = views.search_products("trái cây")

    assert [r["title"] for r in results] == ["Dưa hấu đỏ"]


def test_search_tool_by_category_leaves_out_products_not_in_stock(watermelon):
    watermelon.stock_count = 0
    watermelon.save()

    assert views.search_products("trái cây") == [{"message": "No matching products found."}]


def test_search_tool_does_not_match_a_deleted_category(watermelon):
    watermelon.category.delete()  # soft delete: the shop no longer shows this category

    assert views.search_products("trái cây") == [{"message": "No matching products found."}]


def test_search_tool_prefers_title_matches_over_category_matches(product):
    # "rau" is in the title of one product and in the category of both. A title
    # that matches keeps the answer as it was before L-83; the category is only a fallback.
    spinach = Product.objects.create(
        title="Rau mồng tơi 400gr", category=product.category, price=Decimal("15000.00"),
        stock_count=10, product_status="published",
    )

    results = views.search_products("rau")

    assert [r["title"] for r in results] == [spinach.title]


def test_search_tool_tells_gemini_it_can_search_a_category_name():
    # Gemini reads the docstring as the tool description; only the real Gemini
    # shows whether it follows it (ai_eval).
    assert "category" in views.search_products.__doc__


def test_system_instruction_tells_gemini_the_quantity_counts_units_sold():
    # L-84, D-069: "một chục hộp trứng" became 1 box of 10 eggs, "5 quả chuối"
    # became 5 kg. Only the real Gemini shows whether it follows this: case B3
    # of ai_eval and the extra sentences of D-069.
    assert "units the product is sold in" in views.SYSTEM_INSTRUCTION


def test_bestsellers_tool_does_not_return_deleted_product(product):
    product.featured = True
    product.save()
    product.delete()  # L-28

    assert views.get_bestsellers() == []


def test_bestsellers_tool_does_not_return_product_hidden_from_store(product):
    # L-10: the same visibility question as the store, in every AI tool.
    product.featured = True
    product.product_status = "disabled"
    product.save()

    assert views.get_bestsellers() == []


# ---------- chat endpoint (UC-15, UC-17, UC-18) ----------


def test_chat_without_gemini_key_explains_it_is_not_configured(client):
    response = ask(client, "Hello", language="en")

    assert response.status_code == 200
    assert "Gemini API Key is missing" in response.json()["reply"]


def test_chat_rejects_empty_message(client, gemini_chat):
    response = ask(client, "")

    assert response.status_code == 400


def test_chat_returns_gemini_text_answer(client, gemini_chat):
    gemini_chat.send_message.side_effect = [gemini_reply("Chào bạn, mình giúp gì được?")]

    response = ask(client, "Xin chào")

    assert response.json() == {"reply": "Chào bạn, mình giúp gì được?"}


def test_ai_add_to_cart_asks_user_to_confirm_before_adding(client, product, gemini_chat):
    # UC-17: the assistant proposes, the user confirms in the chat window.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=2.0)
    ]

    response = ask(client, "Thêm 2 cà rốt vào giỏ")

    body = response.json()
    assert body["action"] == "confirm_add_cart"
    assert (body["product"]["pid"], body["product"]["qty"]) == (product.p_id, 2)
    assert "cart_data_obj" not in client.session  # nothing added yet


def test_ai_add_to_cart_with_unknown_product_tells_gemini_not_found(client, gemini_chat):
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id="khongtontai", qty=1),
        gemini_reply("Xin lỗi, mình không tìm thấy sản phẩm này."),
    ]

    response = ask(client, "Thêm sản phẩm lạ vào giỏ")

    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Product not found"}
    assert "action" not in response.json()


def test_ai_search_then_add_to_cart_in_one_turn_asks_user_to_confirm(client, product, gemini_chat):
    # UC-16, UC-17, L-30: "find it and add one" makes Gemini search, then ask for the
    # cart with the p_id it just found. On the host the second answer has no text, so
    # reading response.text raised and the customer got the connection error.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="search_products", query="cà rốt"),
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=1),
    ]

    response = ask(client, "Tìm cà rốt rồi thêm 1 cái vào giỏ giúp mình")

    body = response.json()
    assert body.get("action") == "confirm_add_cart"
    assert (body["product"]["pid"], body["product"]["qty"]) == (product.p_id, 1)


def test_ai_bestsellers_then_search_then_add_to_cart_in_one_turn_asks_user_to_confirm(
    client, product, gemini_chat
):
    # L-30: the bestseller list carries no p_id, so "add the most popular one" takes
    # three tools in a row, the most one message may use.
    product.featured = True
    product.save()
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="get_bestsellers"),
        gemini_reply(tool="search_products", query=product.title),
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=1),
    ]

    response = ask(client, "Thêm món bán chạy nhất vào giỏ giúp mình")

    assert response.json().get("action") == "confirm_add_cart"
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"]["result"][0]["title"] == product.title


def test_ai_still_calling_tools_after_three_asks_user_to_go_step_by_step(client, product, gemini_chat):
    # L-30: one message may use three tools. If Gemini wants a fourth, there is no
    # text to show; the customer is asked to go step by step, not told the
    # connection failed.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="search_products", query="cà rốt") for _ in range(4)
    ]

    response = ask(client, "Tìm cà rốt, cà chua, khoai tây rồi thêm hết vào giỏ")

    assert response.status_code == 200
    assert response.json()["reply"] == (
        "Xin lỗi, mình chưa làm xong yêu cầu này trong một lượt. Bạn nói lần lượt từng bước giúp mình nhé?"
    )


def test_ai_search_answer_keeps_results_for_the_next_message(client, product, gemini_chat):
    # UC-16: a plain answer after a search still carries the results, so that the
    # chat window can send them back with the next message ("add the first one").
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="search_products", query="cà rốt"),
        gemini_reply("Shop có Cà rốt Đà Lạt, 25.000 VND."),
    ]

    response = ask(client, "Có cà rốt không?")

    body = response.json()
    assert body["reply"] == "Shop có Cà rốt Đà Lạt, 25.000 VND."
    assert product.p_id in body["hidden_context"]
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"]["result"][0]["title"] == product.title


def test_ai_checkout_request_sends_user_to_checkout(client, product, gemini_chat):
    # UC-18
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 1})
    gemini_chat.send_message.side_effect = [gemini_reply(tool="request_checkout")]

    response = ask(client, "Thanh toán giúp mình")

    assert response.json()["action"] == "confirm_checkout"


def test_ai_checkout_with_an_empty_cart_does_not_offer_checkout(client, gemini_chat):
    # UC-18, SRS §6.1, L-41: an empty cart makes the assistant ask for items first.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_checkout"),
        gemini_reply("Giỏ của bạn đang trống, bạn muốn mua gì nào?"),
    ]

    response = ask(client, "Thanh toán giúp mình")

    assert response.json() == {"reply": "Giỏ của bạn đang trống, bạn muốn mua gì nào?"}
    # Gemini is told why, so it can say so.
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "The cart is empty"}


def test_ai_checkout_after_the_last_item_was_removed_does_not_offer_checkout(client, product, gemini_chat):
    # L-41, the boundary: the session still holds a cart, but nothing is in it.
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 1})
    client.post(reverse("core:delete-from-cart"), {"id": product.id})
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_checkout"),
        gemini_reply("Giỏ của bạn đang trống, bạn muốn mua gì nào?"),
    ]

    response = ask(client, "Thanh toán giúp mình")

    assert "action" not in response.json()


@pytest.mark.parametrize("gone", ["sold_out", "deleted"])
def test_ai_checkout_when_the_only_item_is_gone_does_not_offer_checkout(client, product, gemini_chat, gone):
    # UC-18, AC-18.2, L-74: the only line of the cart sold out (or was deleted by
    # the staff) after the customer added it, and no page has refreshed the cart
    # since. The cart holds nothing that can be bought, so it counts as empty.
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 1})
    if gone == "sold_out":
        product.stock_count = 0
        product.save()
    else:
        product.delete()  # soft delete, as the staff pages do
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_checkout"),
        gemini_reply("Giỏ của bạn đang trống, bạn muốn mua gì nào?"),
    ]

    response = ask(client, "Thanh toán giúp mình")

    assert "action" not in response.json()
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "The cart is empty"}


def test_chat_over_gemini_quota_asks_user_to_retry_later(client, gemini_chat):
    gemini_chat.send_message.side_effect = Exception("429 Quota exceeded. Please retry in 12.5s")

    response = ask(client, "Xin chào")

    assert response.status_code == 200
    assert response.json()["retry_after"] == 12


def test_ai_add_to_cart_refuses_out_of_stock_product(client, product, gemini_chat):
    product.stock_count = 0
    product.save()
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=1),
        gemini_reply("Sản phẩm này đã hết hàng."),
    ]

    response = ask(client, "Thêm cà rốt vào giỏ")

    assert response.json().get("action") != "confirm_add_cart"
    # Gemini is told why, so it can say so instead of inventing an answer.
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Product is out of stock"}


def test_ai_add_to_cart_refuses_product_hidden_from_store(client, product, gemini_chat):
    # L-10: a product the shop has hidden does not exist for the assistant either.
    product.product_status = "disabled"
    product.save()
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=1),
        gemini_reply("Xin lỗi, mình không tìm thấy sản phẩm này."),
    ]

    response = ask(client, "Thêm cà rốt vào giỏ")

    assert response.json().get("action") != "confirm_add_cart"
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Product not found"}


# ---------- each customer message reaches Gemini once (L-13) ----------


def test_chat_sends_new_message_to_gemini_only_once(client, gemini_chat):
    # L-13: the chat window also put the new message at the end of `history`, so
    # Gemini read "2" twice in a row and proposed 22.
    gemini_chat.send_message.side_effect = [gemini_reply("Mình thêm 2 thùng nhé?")]
    history = [
        {"role": "assistant", "content": "Bạn muốn mua mấy thùng?"},
        {"role": "user", "content": "2"},
    ]

    ask(client, "2", history=history)

    gemini_history = views.models[views.GEMINI_MODELS[0]].start_chat.call_args.kwargs["history"]
    assert gemini_history == [{"role": "model", "parts": ["Bạn muốn mua mấy thùng?"]}]
    gemini_chat.send_message.assert_called_once()
    assert gemini_chat.send_message.call_args.args == ("2",)


@pytest.mark.parametrize("history", [{"role": "user"}, 5])
def test_chat_with_history_that_is_not_a_list_does_not_crash(client, gemini_chat, history):
    # `history` is written by the browser. Something that is not a list ends in
    # the usual "connection trouble" answer, not in a server error.
    response = ask(client, "2", history=history)

    assert response.status_code == 200
    assert "reply" in response.json()


def test_chat_keeps_an_earlier_turn_with_the_same_words(client, gemini_chat):
    # Only a copy right at the end is dropped: the customer may well have said
    # "2" before, and that turn belongs to the conversation.
    gemini_chat.send_message.side_effect = [gemini_reply("Mình thêm 2 thùng nữa nhé?")]
    history = [
        {"role": "user", "content": "2"},
        {"role": "assistant", "content": "Bạn muốn mua thêm mấy thùng?"},
    ]

    ask(client, "2", history=history)

    gemini_history = views.models[views.GEMINI_MODELS[0]].start_chat.call_args.kwargs["history"]
    assert gemini_history == [
        {"role": "user", "parts": ["2"]},
        {"role": "model", "parts": ["Bạn muốn mua thêm mấy thùng?"]},
    ]


# ---------- quantity the assistant may propose (UC-17, L-14) ----------


def test_ai_add_to_cart_refuses_quantity_above_stock(client, product, gemini_chat):
    # L-14: 22 asked, 10 left. The assistant used to propose 22 and the cart took
    # 10; now Gemini is told how many are left so it can say so.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=22),
        gemini_reply("Kho chỉ còn 10, bạn lấy 10 nhé?"),
    ]

    response = ask(client, "Thêm 22 cà rốt vào giỏ")

    assert response.json().get("action") != "confirm_add_cart"
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Only 10 left in stock"}


def test_ai_add_to_cart_proposes_quantity_equal_to_stock(client, product, gemini_chat):
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=10)
    ]

    response = ask(client, "Thêm 10 cà rốt vào giỏ")

    body = response.json()
    assert body["action"] == "confirm_add_cart"
    assert body["product"]["qty"] == 10


def test_ai_add_to_cart_counts_what_the_cart_already_holds(client, product, gemini_chat):
    # L-18: the cart adds to its line, so 3 more on top of 8 is 11, and 10 are left.
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 8})
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=3),
        gemini_reply("Giỏ đã có 8, kho còn 10, bạn lấy thêm 2 nhé?"),
    ]

    response = ask(client, "Thêm 3 cà rốt nữa")

    assert response.json().get("action") != "confirm_add_cart"
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {
        "error": "Only 10 left in stock and the cart already has 8"
    }


def test_ai_add_to_cart_proposes_exactly_what_still_fits(client, product, gemini_chat):
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 8})
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=2)
    ]

    response = ask(client, "Thêm 2 cà rốt nữa")

    body = response.json()
    assert body["action"] == "confirm_add_cart"
    assert body["product"]["qty"] == 2


@pytest.mark.parametrize("qty", [0, -2])
def test_ai_add_to_cart_refuses_quantity_below_one(client, product, gemini_chat, qty):
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=qty),
        gemini_reply("Bạn muốn lấy mấy thùng?"),
    ]

    response = ask(client, "Thêm cà rốt vào giỏ")

    assert response.json().get("action") != "confirm_add_cart"
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Quantity must be at least 1"}


# ---------- fixed text of the chat follows the page language (UC-15, L-15) ----------


@pytest.mark.parametrize(
    ("language", "question"),
    [
        ("vi", "Bạn có muốn thêm **2x Cà rốt Đà Lạt** vào giỏ hàng không? "
               "Đơn giá 25.000 ₫, thành tiền **50.000 ₫**."),
        ("en", "Would you like to add **2x Cà rốt Đà Lạt** to your cart? "
               "Unit price 25.000 ₫, total **50.000 ₫**."),
    ],
)
def test_ai_add_to_cart_question_follows_page_language(client, product, gemini_chat, language, question):
    # /api/v1/ is outside i18n_patterns, so the chat window sends the language of
    # the page it sits on.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=2)
    ]

    response = ask(client, "Thêm 2 cà rốt vào giỏ", language=language)

    assert response.json()["reply"] == question


def test_quota_message_is_in_english_on_the_english_site(client, gemini_chat):
    gemini_chat.send_message.side_effect = Exception("429 Quota exceeded. Please retry in 12.5s")

    response = ask(client, "Hello", language="en")

    assert "Please wait **12 seconds**" in response.json()["reply"]


def test_chat_with_unknown_language_answers_in_vietnamese(client, product, gemini_chat):
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 1})  # L-41
    gemini_chat.send_message.side_effect = [gemini_reply(tool="request_checkout")]

    response = ask(client, "Thanh toán giúp mình", language="fr")

    assert response.json()["reply"].startswith("Bạn có thể xem lại")


def test_chat_with_language_that_is_not_text_answers_in_vietnamese(client, product, gemini_chat):
    # The request body is the browser's to write; a list here must not crash.
    client.post(reverse("core:add-to-cart"), {"id": product.id, "qty": 1})  # L-41
    gemini_chat.send_message.side_effect = [gemini_reply(tool="request_checkout")]

    response = ask(client, "Thanh toán giúp mình", language=["en"])

    assert response.status_code == 200
    assert response.json()["reply"].startswith("Bạn có thể xem lại")


@pytest.mark.parametrize(
    ("language", "button", "user_reply"),
    [
        ("vi", "Có, thêm vào giỏ", "Có, thêm giúp mình nhé."),
        ("en", "Yes, Add to Cart", "Yes, please add it."),
    ],
)
def test_chat_window_text_follows_page_language(client, language, button, user_reply):
    # The same reason as test_order_history.py: a request to /en/ would leave the
    # test thread in English, override() switches it back.
    with translation.override(language):
        page = client.get(reverse("core:index")).content.decode()

    assert f'addButton: "{button}"' in page
    assert f'yesAdd: "{user_reply}"' in page
    assert f'language: "{language}"' in page
    assert f"href = '/{language}/cart/'" in page  # the checkout button keeps the language


# ---------- control over what the assistant proposes (UC-17, SRS §6.2, D-048) ----------


@pytest.fixture
def baby_carrot(product):
    """A second product that a search for "cà rốt" also finds: 40,000 VND, 10 left."""
    return Product.objects.create(
        title="Cà rốt baby", category=product.category, price=Decimal("40000.00"),
        stock_count=10, product_status="published",
    )


def propose(gemini_chat, product, qty, search=None):
    """Script Gemini to search for `search` (if given), then propose `qty` of `product`."""
    replies = [gemini_reply(tool="search_products", query=search)] if search else []
    replies.append(gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=qty))
    gemini_chat.send_message.side_effect = replies


def test_confirm_question_shows_unit_price_and_total(client, product, gemini_chat):
    # AC-17.1: 3 x 25,000 VND, written like the shop pages write prices.
    propose(gemini_chat, product, 3)

    body = ask(client, "Thêm 3 cà rốt vào giỏ").json()

    assert body["reply"].endswith("Đơn giá 25.000 ₫, thành tiền **75.000 ₫**.")
    assert (body["product"]["price"], body["product"]["total"]) == ("25000.00", "75000.00")


def test_confirm_question_uses_the_price_in_the_database(client, product, gemini_chat):
    # AC-17.1: Gemini only names the product; the price is read when it asks.
    Product.objects.filter(pk=product.pk).update(price=Decimal("27500.00"))
    propose(gemini_chat, product, 2)

    body = ask(client, "Thêm 2 cà rốt vào giỏ").json()

    assert "thành tiền **55.000 ₫**" in body["reply"]


def test_search_results_give_gemini_whole_vnd_without_float(product):
    # D-048: money is not written through float.
    assert views.search_products("cà rốt")[0]["price"] == "25000 VND"


def test_more_than_ten_units_makes_the_assistant_ask_again(client, product, gemini_chat):
    # AC-17.2: 11 is the first quantity above the threshold.
    Product.objects.filter(pk=product.pk).update(stock_count=50)
    propose(gemini_chat, product, 11)

    body = ask(client, "Thêm 11 cà rốt vào giỏ").json()

    assert body["action"] == "confirm_add_cart"
    assert body["reply"].startswith("11 là số lượng lớn hơn thường lệ, bạn kiểm tra lại giúp mình nhé.")
    assert body["product"]["large_qty"] is True
    assert body["product"]["label"] == "Đúng 11, thêm vào giỏ"


def test_ten_units_is_asked_as_usual(client, product, gemini_chat):
    # AC-17.2, the boundary: 10 is not above the threshold.
    propose(gemini_chat, product, 10)

    body = ask(client, "Thêm 10 cà rốt vào giỏ").json()

    assert body["reply"].startswith("Bạn có muốn thêm **10x Cà rốt Đà Lạt**")
    assert body["product"]["large_qty"] is False
    assert body["product"]["label"] == "Có, thêm vào giỏ"


def test_large_quantity_above_stock_is_still_refused(client, product, gemini_chat):
    # AC-17.2: the threshold does not replace the stock limit (10 left).
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="request_add_to_cart", product_url_id=product.p_id, qty=30),
        gemini_reply("Kho chỉ còn 10."),
    ]

    response = ask(client, "Thêm 30 cà rốt vào giỏ")

    assert "action" not in response.json()
    second_message = gemini_chat.send_message.call_args_list[1].args[0]
    assert second_message[0]["function_response"]["response"] == {"error": "Only 10 left in stock"}


@pytest.mark.parametrize(
    ("language", "warning", "label"),
    [
        ("vi", "11 là số lượng lớn hơn thường lệ", "Đúng 11, thêm vào giỏ"),
        ("en", "11 is more than usual, please check the quantity.", "Yes, add 11 to cart"),
    ],
)
def test_large_quantity_question_follows_page_language(client, product, gemini_chat, language, warning, label):
    Product.objects.filter(pk=product.pk).update(stock_count=50)
    propose(gemini_chat, product, 11)

    body = ask(client, "Add 11 carrots", language=language).json()

    assert body["reply"].startswith(warning)
    assert body["product"]["label"] == label


def test_two_matches_let_the_customer_choose(client, product, baby_carrot, gemini_chat):
    # AC-17.3: the search found two, Gemini picked one; the customer gets both.
    propose(gemini_chat, baby_carrot, 2, search="cà rốt")

    body = ask(client, "Tìm cà rốt rồi thêm 2 cái vào giỏ").json()

    assert body["action"] == "choose_product"
    assert "product" not in body
    assert [(c["pid"], c["qty"]) for c in body["choices"]] == [(product.p_id, 2), (baby_carrot.p_id, 2)]
    assert [c["label"] for c in body["choices"]] == [
        "Thêm 2x Cà rốt Đà Lạt - 50.000 ₫",
        "Thêm 2x Cà rốt baby - 80.000 ₫",
    ]
    assert "cart_data_obj" not in client.session  # nothing added yet


def test_choices_stay_in_the_history_for_an_answer_in_words(client, product, baby_carrot, gemini_chat):
    # AC-17.3: the customer may type "the second one" instead of clicking.
    propose(gemini_chat, baby_carrot, 1, search="cà rốt")

    body = ask(client, "Thêm cà rốt vào giỏ").json()

    assert baby_carrot.p_id in body["hidden_context"]


def test_confirm_question_keeps_the_search_results_for_a_changed_quantity(client, product, gemini_chat):
    # L-38: "sorry, only 10" comes in the next message. Without the search results
    # in the history Gemini had only the product name and guessed the id.
    propose(gemini_chat, product, 2, search="cà rốt")

    body = ask(client, "Tìm cà rốt rồi thêm 2 cái vào giỏ").json()

    assert body["action"] == "confirm_add_cart"
    assert product.p_id in body["hidden_context"]


def test_choices_leave_out_products_that_cannot_take_the_quantity(client, product, baby_carrot, gemini_chat):
    # AC-17.3: with 1 baby carrot left, only one product can take 2, so there is
    # nothing to choose between.
    Product.objects.filter(pk=baby_carrot.pk).update(stock_count=1)
    propose(gemini_chat, product, 2, search="cà rốt")

    body = ask(client, "Tìm cà rốt rồi thêm 2 cái vào giỏ").json()

    assert body["action"] == "confirm_add_cart"
    assert body["product"]["pid"] == product.p_id


def test_choice_with_a_large_quantity_also_asks_again(client, product, baby_carrot, gemini_chat):
    # AC-17.2 and AC-17.3 together.
    Product.objects.filter(pk__in=[product.pk, baby_carrot.pk]).update(stock_count=50)
    propose(gemini_chat, product, 12, search="cà rốt")

    body = ask(client, "Thêm 12 cà rốt").json()

    assert body["action"] == "choose_product"
    assert body["reply"].startswith("12 là số lượng lớn hơn thường lệ")
    assert all(c["large_qty"] for c in body["choices"])


def test_only_the_latest_search_of_the_message_counts(client, product, baby_carrot, gemini_chat):
    # AC-17.4: Gemini narrowed "cà rốt" (two) down to "cà rốt baby" (one).
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="search_products", query="cà rốt"),
        gemini_reply(tool="search_products", query="cà rốt baby"),
        gemini_reply(tool="request_add_to_cart", product_url_id=baby_carrot.p_id, qty=1),
    ]

    body = ask(client, "Thêm 1 cà rốt baby").json()

    assert body["action"] == "confirm_add_cart"
    assert body["product"]["pid"] == baby_carrot.p_id


def test_a_pick_from_an_earlier_message_is_not_questioned(client, product, baby_carrot, gemini_chat):
    # AC-17.4: the list was shown in the turn before; "the second one" is a choice.
    history = [
        {"role": "user", "content": "Có cà rốt không?"},
        {"role": "assistant", "content": "Có Cà rốt Đà Lạt và Cà rốt baby."},
        {"role": "user", "content": str(views.search_results([product, baby_carrot])), "hidden": True},
    ]
    propose(gemini_chat, baby_carrot, 1)

    body = ask(client, "Thêm cái thứ hai", history=history).json()

    assert body["action"] == "confirm_add_cart"
    assert body["product"]["pid"] == baby_carrot.p_id


# ---------- Gemini slow or overloaded (UC-15, L-37, D-051, D-060) ----------


def test_every_gemini_call_gives_up_after_8_seconds_without_retrying(client, product, gemini_chat):
    # L-37: on a 503 the library retried by itself for up to 600 s, so gunicorn
    # (30 s) killed the worker before the "connection trouble" answer. Four calls
    # cover the four places that talk to Gemini: the message itself, then the
    # answers to get_bestsellers, search_products and request_add_to_cart.
    gemini_chat.send_message.side_effect = [
        gemini_reply(tool="get_bestsellers"),
        gemini_reply(tool="search_products", query="cà rốt"),
        gemini_reply(tool="request_add_to_cart", product_url_id="khongtontai", qty=1),
        gemini_reply("Xin lỗi, mình không tìm thấy sản phẩm này."),
    ]

    ask(client, "Thêm món bán chạy nhất vào giỏ giúp mình")

    calls = gemini_chat.send_message.call_args_list
    assert len(calls) == 4
    assert [c.kwargs.get("request_options") for c in calls] == [{"timeout": 8, "retry": None}] * 4


def test_deadline_reaches_the_gemini_client_through_the_real_library(monkeypatch):
    # L-37: the mocked chat above accepts any argument at all. Here the chat
    # session is the library's own and only the client under it is fake, so a
    # library version that dropped request_options would show up. retry=None is
    # what turns the retry off: google-api-core skips a decorator that is None.
    real_model = genai.GenerativeModel("gemini-test")
    real_model._client = MagicMock()
    real_model._client.generate_content.return_value = protos.GenerateContentResponse(
        candidates=[protos.Candidate(
            content=protos.Content(role="model", parts=[protos.Part(text="Chào bạn")]),
            finish_reason=protos.Candidate.FinishReason.STOP,
        )]
    )

    monkeypatch.setattr(views, "models", {name: real_model for name in views.GEMINI_MODELS})

    reply = views.GeminiChat(history=[]).send("Xin chào")

    assert reply.text == "Chào bạn"
    assert real_model._client.generate_content.call_args.kwargs == {"timeout": 8, "retry": None}


def test_failed_call_leaves_the_chat_history_unchanged_in_the_real_library():
    # D-060 hands chat.history to the next model after a failure and sends the
    # same content again. That is only safe if the library does not keep the
    # failed content in the history; a library upgrade that did would show here.
    real_model = genai.GenerativeModel("gemini-test")
    real_model._client = MagicMock()
    real_model._client.generate_content.side_effect = ServiceUnavailable("busy")
    chat = real_model.start_chat(history=[{"role": "user", "parts": ["Chào"]}])

    with pytest.raises(ServiceUnavailable):
        chat.send_message("Shop có cà rốt không?")

    assert [c.parts[0].text for c in chat.history] == ["Chào"]


@pytest.mark.parametrize(
    "error",
    [
        ServiceUnavailable("This model is currently experiencing high demand."),
        DeadlineExceeded("Deadline Exceeded"),  # what the 8 s deadline raises
    ],
)
def test_gemini_overloaded_or_too_slow_answers_connection_trouble(client, gemini_chat, error):
    # L-37: both errors now reach the answer that was written for them. Every
    # model fails here (they share the mock), so the fallback (D-060) ends there too.
    gemini_chat.send_message.side_effect = error

    response = ask(client, "Xin chào")

    assert response.status_code == 200
    assert response.json() == {"reply": "Mình đang gặp trục trặc kết nối. Bạn thử lại sau nhé!"}


# ---------- several products in one message (UC-16, UC-17, AC-17.10, L-104) ----------


def several_calls(*calls):
    """One Gemini answer holding several tool calls, given as (tool, args) pairs."""
    return SimpleNamespace(parts=[
        SimpleNamespace(function_call=SimpleNamespace(name=tool, args=args)) for tool, args in calls
    ])


def add_call(product_or_pid, qty):
    pid = getattr(product_or_pid, "p_id", product_or_pid)
    return ("request_add_to_cart", {"product_url_id": pid, "qty": qty})


def test_two_products_in_one_message_are_not_silently_dropped(client, product, watermelon, gemini_chat):
    # L-104, found by tester NT1 on 07/12/2026: "cho tui 2 phần đùi bò và 1 phần
    # dưa hấu nha" got a question about the beef only, with no word about the
    # watermelon. Gemini asks for both in one answer: the first is proposed, and
    # the question names the second so the customer asks for it next (AC-17.10).
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu nha").json()

    assert body["action"] == "confirm_add_cart"
    assert (body["product"]["pid"], body["product"]["qty"]) == (product.p_id, 2)
    assert body["reply"].endswith(
        "Bạn còn hỏi thêm **1x Dưa hấu đỏ**. Mình thêm từng sản phẩm một: "
        "bạn xác nhận món này xong thì mình hiện nút để thêm món tiếp theo nhé."
    )
    assert "cart_data_obj" not in client.session  # nothing added yet


def test_other_products_go_to_the_chat_window_as_data(client, product, watermelon, gemini_chat):
    # L-105: the chat window answers the confirmation click by itself, without
    # Gemini. It gets the products still to come so it can remind the customer
    # and offer a button for them, instead of inviting them to check out.
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu nha").json()

    assert [item["text"] for item in body["later"]] == ["1x Dưa hấu đỏ"]


def test_next_product_comes_with_what_one_click_adds(client, product, watermelon, gemini_chat):
    # L-106, found by tester NT2 on 08/12/2026: the "add next" button asked the
    # assistant, which asked to confirm the watermelon once more. The button
    # now adds it itself, so it needs the product and shows the total.
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu nha").json()

    next_product = body["later"][0]["product"]
    assert (next_product["id"], next_product["qty"]) == (str(watermelon.id), 1)
    assert next_product["label"] == "Thêm tiếp: 1x Dưa hấu đỏ - 45.000 ₫"
    assert "cart_data_obj" not in client.session  # still nothing added


@pytest.mark.parametrize("stock, qty", [(0, 1), (2, 3), (15, 11)], ids=["sold out", "short", "large qty"])
def test_next_product_that_cannot_go_in_as_asked_is_left_to_the_assistant(
    client, product, watermelon, gemini_chat, stock, qty
):
    # AC-17.2, AC-17.7: what the stock cannot cover, or a quantity above
    # LARGE_QTY, is not added with one click; its button asks the assistant,
    # which explains or asks about the quantity again (L-105 way).
    Product.objects.filter(pk=watermelon.pk).update(stock_count=stock)
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, qty))]

    body = ask(client, "Cho tui 2 cà rốt và dưa hấu").json()

    assert body["later"] == [{"text": f"{qty}x Dưa hấu đỏ"}]


def test_no_other_products_means_no_list_for_the_chat_window(client, product, gemini_chat):
    propose(gemini_chat, product, 2)

    body = ask(client, "Thêm 2 cà rốt").json()

    assert "later" not in body


def test_a_product_not_found_is_not_offered_by_the_chat_window(client, product, gemini_chat):
    # There is no name to put on the button; the question already asks the
    # customer to say it again.
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call("khongtontai", 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 món lạ").json()

    assert "later" not in body


def test_one_product_in_a_message_has_no_note_about_other_products(client, product, gemini_chat):
    # AC-17.1 unchanged: the note is only there when something is left.
    propose(gemini_chat, product, 2)

    body = ask(client, "Thêm 2 cà rốt").json()

    assert body["reply"].endswith("thành tiền **50.000 ₫**.")


def test_note_about_other_products_follows_page_language(client, product, watermelon, gemini_chat):
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, 1))]

    body = ask(client, "2 carrots and 1 watermelon please", language="en").json()

    assert "You also asked for **1x Dưa hấu đỏ**." in body["reply"]


def test_second_product_that_does_not_exist_is_asked_again_by_name(client, product, gemini_chat):
    # AC-17.10: an id that matches nothing cannot be named, but the customer
    # still learns that one product was not found.
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call("khongtontai", 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 món lạ").json()

    assert body["action"] == "confirm_add_cart"
    assert body["reply"].endswith(
        "Còn một sản phẩm bạn hỏi mà mình chưa tìm thấy, bạn nhắc lại tên giúp mình nhé."
    )


def test_second_product_out_of_stock_is_named_and_checked_when_asked(client, product, watermelon, gemini_chat):
    # The note does not check the stock of the products still to come: the
    # customer asks for them next, and the usual refusal (L-9) comes then.
    Product.objects.filter(pk=watermelon.pk).update(stock_count=0)
    gemini_chat.send_message.side_effect = [several_calls(add_call(product, 2), add_call(watermelon, 1))]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu").json()

    assert body["product"]["pid"] == product.p_id
    assert "**1x Dưa hấu đỏ**" in body["reply"]


def test_first_product_refused_tells_gemini_the_others_wait(client, product, watermelon, gemini_chat):
    # AC-17.10: the first product is out of stock. Gemini hears why, and hears
    # that the watermelon was not proposed yet, so it can tell the customer both.
    Product.objects.filter(pk=product.pk).update(stock_count=0)
    gemini_chat.send_message.side_effect = [
        several_calls(add_call(product, 2), add_call(watermelon, 1)),
        gemini_reply("Cà rốt đã hết hàng. Bạn có muốn lấy 1 dưa hấu không?"),
    ]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu").json()

    answers = gemini_chat.send_message.call_args_list[1].args[0]
    assert [a["function_response"]["response"] for a in answers] == [
        {"error": "Product is out of stock"},
        {"error": views.ONE_AT_A_TIME},
    ]
    assert "action" not in body


def test_two_searches_in_one_answer_are_both_answered(client, product, watermelon, gemini_chat):
    # L-104 on the real Gemini (probe of 08/12/2026): for two products it sends
    # one search per product in the same answer. Only the first used to be
    # answered, so Gemini searched again and again.
    gemini_chat.send_message.side_effect = [
        several_calls(("search_products", {"query": "cà rốt"}), ("search_products", {"query": "dưa hấu"})),
        gemini_reply("Shop có Cà rốt Đà Lạt và Dưa hấu đỏ."),
    ]

    body = ask(client, "Có cà rốt với dưa hấu không?").json()

    answers = gemini_chat.send_message.call_args_list[1].args[0]
    assert [a["function_response"]["response"]["result"][0]["title"] for a in answers] == [
        product.title, watermelon.title,
    ]
    # Both lists stay in the history, for "add both" in the next message.
    assert product.p_id in body["hidden_context"]
    assert watermelon.p_id in body["hidden_context"]


def test_two_searches_then_two_products_proposes_the_first_and_names_the_second(
    client, product, watermelon, gemini_chat
):
    # The whole flow of NT1's message: two searches in one answer, then two cart
    # requests in the next.
    gemini_chat.send_message.side_effect = [
        several_calls(("search_products", {"query": "cà rốt"}), ("search_products", {"query": "dưa hấu"})),
        several_calls(add_call(product, 2), add_call(watermelon, 1)),
    ]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu nha").json()

    assert (body["product"]["pid"], body["product"]["qty"]) == (product.p_id, 2)
    assert "**1x Dưa hấu đỏ**" in body["reply"]
    assert watermelon.p_id in body["hidden_context"]


def test_choices_come_only_from_the_search_that_found_the_product(
    client, product, baby_carrot, watermelon, gemini_chat
):
    # AC-17.3 with two searches in one answer: the carrot search, the last one,
    # found two, but the watermelon came from the other search, so there is
    # nothing to choose. Taking the last search would offer two carrots.
    gemini_chat.send_message.side_effect = [
        several_calls(("search_products", {"query": "dưa hấu"}), ("search_products", {"query": "cà rốt"})),
        gemini_reply(tool="request_add_to_cart", product_url_id=watermelon.p_id, qty=1),
    ]

    body = ask(client, "Thêm 1 dưa hấu, à mà có cà rốt không?").json()

    assert body["action"] == "confirm_add_cart"
    assert body["product"]["pid"] == watermelon.p_id


def test_choices_with_a_second_product_also_name_it(client, product, baby_carrot, watermelon, gemini_chat):
    # AC-17.3 and AC-17.10 together: the customer picks a carrot by button, and
    # the watermelon is named under the buttons' question.
    gemini_chat.send_message.side_effect = [
        several_calls(("search_products", {"query": "cà rốt"}), ("search_products", {"query": "dưa hấu"})),
        several_calls(add_call(product, 2), add_call(watermelon, 1)),
    ]

    body = ask(client, "Cho tui 2 cà rốt và 1 dưa hấu").json()

    assert body["action"] == "choose_product"
    assert [c["pid"] for c in body["choices"]] == [product.p_id, baby_carrot.p_id]
    assert "**1x Dưa hấu đỏ**" in body["reply"]
