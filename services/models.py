# services/models.py
from about.models import TeamMember
from django.db import models
from django.contrib.auth.models import User
from cloudinary.models import CloudinaryField

from home.models import Service

from django.utils.text import slugify
from django.utils.crypto import get_random_string
class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True,null=True, help_text="Auto-generated slug for URLs")
    image = CloudinaryField(verbose_name="صورة القسم")

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def upload_to(self, filename):
        """Define the upload path for category images using the slug."""
        return f"category_images/{self.slug}/{filename}"

    def generate_unique_slug(self, new_slug=None):
        """Generate a unique slug based on the category name."""
        if new_slug is not None:
            slug = new_slug
        else:
            slug = slugify(self.name)
        klass = self.__class__
        qs_exists = klass.objects.filter(slug=slug).exists()
        if qs_exists:
            new_slug = f"{slug}-{get_random_string(length=4)}"
            return self.generate_unique_slug(new_slug=new_slug)
        return slug

    def save(self, *args, **kwargs):
        """Automatically generate a slug if not provided."""
        if not self.slug:
            self.slug = self.generate_unique_slug()
        super().save(*args, **kwargs)

class SpecialService(Service):
    
    owner = models.ForeignKey(
        TeamMember, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='special_services'
    )
    
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='services',
        verbose_name="services"
    )
    # إضافة حقول جديدة إذا كنت تحتاج إلى توسيع النموذج
    
    

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(
    SpecialService,
    on_delete=models.CASCADE
)
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    appointment_date = models.DateField(null=True, blank=True)  # العميل يحددها بعد الدفع

    def __str__(self):
        return f"{self.user.username} - {self.service.name}"
    
    
class Payment(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    service = models.ForeignKey(
        SpecialService,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    amount_usd = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    amount_ils = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    transaction_id = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=50
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):

        return (
            f"Payment {self.transaction_id} - "
            f"{self.user.username if self.user else 'Guest'}"
        )