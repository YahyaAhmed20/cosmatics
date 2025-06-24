# services/admin.py

from django.contrib import admin
from .models import SpecialService,Booking,Category,Payment

@admin.register(SpecialService)
class SpecialServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'owner')  # عرض اسم الخدمة، السعر، والمالك
    list_filter = ('owner',)  # فلترة الخدمات حسب المالك
    search_fields = ('name', 'owner__name')  # البحث باستخدام اسم الخدمة أو اسم المالك
    
admin.site.register(Category)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'get_user', 'amount_usd', 'amount_ils', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('transaction_id', 'user__username')
    ordering = ('-created_at',)  # عرض أحدث الدفعات أولًا

    def get_user(self, obj):
        return obj.user.username if obj.user else "Guest"
    get_user.short_description = 'User'  # عنوان العمود

    
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('user', 'service', 'is_paid', 'appointment_date', 'created_at')
    list_filter = ('is_paid', 'appointment_date')
    search_fields = ('user__username', 'service__name')