from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from urllib.parse import urlencode

from core.models import Category, Vendor, Product, ProductReview, ProductImage, CartOrder, CartOrderItem, Wishlist, Address, Coupon


# ======================== Soft Delete Admin Mixin ========================

class SoftDeleteAdminMixin:
    """
    Mixin for admin classes of SoftDeleteModel subclasses.
    - Shows all objects (including deleted) via all_objects manager.
    - Adds 'is_deleted' to list_display and list_filter.
    - Provides bulk actions to soft-delete and restore.
    """

    # The edit page only shows the two fields. As boxes, ticking "Is deleted" changed
    # the flag without soft_delete(), so a vendor went away and their products
    # stayed on sale; and saving the page of a deleted vendor sent `deleted_at` back
    # without its microseconds, after which restore() found none of their products
    # (L-89). Deleting and restoring go through the two actions below.
    readonly_fields = ('is_deleted', 'deleted_at')

    def get_queryset(self, request):
        """Show ALL objects in admin, including soft-deleted ones."""
        return self.model.all_objects.get_queryset()

    def soft_delete_selected(self, request, queryset):
        # One at a time, so that Vendor.soft_delete() also hides the products of the
        # vendor; update() would skip it and leave them on sale (L-36).
        rows = queryset.filter(is_deleted=False)
        for row in rows:
            row.soft_delete()
        self.message_user(request, f"{len(rows)} item(s) soft-deleted.")

    def delete_queryset(self, request, queryset):
        # Django's own "Delete selected" action ends here and calls queryset.delete(),
        # which SoftDeleteQuerySet turns into one UPDATE: same gap as above (L-36).
        for row in queryset:
            row.soft_delete()

    soft_delete_selected.short_description = "Soft delete selected items"

    def restore_selected(self, request, queryset):
        # One at a time, so that Vendor.restore() also brings back the products that
        # were deleted with the vendor; update() would skip it (D-041).
        rows = queryset.filter(is_deleted=True)
        for row in rows:
            row.restore()
        self.message_user(request, f"{len(rows)} item(s) restored.")

    restore_selected.short_description = "Restore selected items"

    actions = ['soft_delete_selected', 'restore_selected']


# ======================== Core Model Admins ========================

class ProductImagesAdmin(admin.TabularInline):
    model = ProductImage

class ProductAdmin(SoftDeleteAdminMixin, admin.ModelAdmin):
    inlines = [ProductImagesAdmin]
    list_display = ['user', 'title', 'product_image', 'category', 'vendor', 'price', 'old_price', 'get_percentage', 'featured', 'product_status', 'is_deleted', 'p_id']
    list_filter = ['is_deleted', 'product_status', 'featured', 'category', 'vendor']

class CategoryAdmin(SoftDeleteAdminMixin, admin.ModelAdmin):
    list_display = ['title', 'category_image', 'is_deleted']
    list_filter = ['is_deleted']

class VendorAdmin(SoftDeleteAdminMixin, admin.ModelAdmin):
    list_display = ['name', 'vendor_image', 'is_deleted']
    list_filter = ['is_deleted']


class CartOrderItemInline(admin.TabularInline):
    model = CartOrderItem
    extra = 0
    fields = ['invoice_no', 'item', 'quantity', 'price', 'total', 'product_status']
    readonly_fields = ['invoice_no', 'item', 'quantity', 'price', 'total', 'product_status']
    can_delete = False  # no "Delete" box on the lines of an order (L-40, UC-25)

class CartOrderAdmin(admin.ModelAdmin):
    list_display = ['customer_type', 'user', 'email', 'payment_method', 'price', 'paid_status', 'order_date', 'product_status', 'oid_link']
    list_filter = ['paid_status', 'payment_method', 'product_status', 'order_date']
    search_fields = ['oid', 'email', 'full_name', 'phone', 'user__email', 'user__username']
    inlines = [CartOrderItemInline]

    def has_delete_permission(self, request, obj=None):
        # Orders are kept for the accounts, so the admin may not delete one for good
        # (UC-25, SRS §6.1). False hides the Delete button and the "Delete selected"
        # action, and Django answers 403 to a delete request sent anyway (L-40).
        # A cancelled order keeps its row with the status 'cancelled' (D-033).
        return False

    def has_add_permission(self, request):
        # Orders come from checkout only (UC-09).
        return False

    def has_change_permission(self, request, obj=None):
        # Read-only (UC-25, L-69): the status, the paid flag and the price change only
        # through the staff page, which moves an order one step at a time and takes
        # the stock once (D-026, D-032, D-033). The page still opens, Django shows it
        # without a Save button and refuses a change sent anyway.
        return False

    def customer_type(self, obj):
        return "Registered" if obj.user else "Guest"

    customer_type.short_description = "Customer Type"

    def oid_link(self, obj):
        changelist_url = reverse('admin:core_cartorderitem_changelist')
        query_string = urlencode({'q': obj.oid})
        return format_html('<a href="{}?{}">{}</a>', changelist_url, query_string, obj.oid)

    oid_link.short_description = "OID"
    oid_link.admin_order_field = 'oid'

class CartOrderItemsAdmin(admin.ModelAdmin):
    list_display = ['order_oid', 'order', 'invoice_no', 'item', 'order_image', 'quantity', 'price', 'total']
    readonly_fields = ['product']  # checkout sets it; the select would not list a deleted product
    list_filter = ['product_status']
    search_fields = ['invoice_no', 'item', 'order__oid', 'order__email', 'order__user__email']

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('order', 'order__user')

    def has_delete_permission(self, request, obj=None):
        # An order line is part of the order: deleting it would change an order that
        # must stay as it was paid (L-40, UC-25), same rule as CartOrderAdmin.
        return False

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        # Read-only for the same reason as CartOrderAdmin (L-69).
        return False

    def order_oid(self, obj):
        return obj.order.oid

    order_oid.short_description = 'Order OID'
    order_oid.admin_order_field = 'order__oid'

class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'review', 'rating']

class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'product']

class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'address', 'mobile', 'status']

class CouponAdmin(SoftDeleteAdminMixin, admin.ModelAdmin):
    list_display = ['code', 'discount', 'active', 'is_deleted']
    list_filter = ['is_deleted', 'active']


admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Vendor, VendorAdmin)
admin.site.register(CartOrder, CartOrderAdmin)
admin.site.register(CartOrderItem, CartOrderItemsAdmin)
admin.site.register(ProductReview, ProductReviewAdmin)
admin.site.register(Wishlist, WishlistAdmin)
admin.site.register(Address, AddressAdmin)
admin.site.register(Coupon, CouponAdmin)