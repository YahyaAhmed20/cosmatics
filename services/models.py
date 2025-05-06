# services/models.py
from about.models import TeamMember
from django.db import models
from django.contrib.auth.models import User

from home.models import Service

from django.utils.text import slugify
from django.utils.crypto import get_random_string
class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True,null=True, help_text="Auto-generated slug for URLs")
    image = models.ImageField(upload_to='category_images/', verbose_name="صورة القسم")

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
    
    slug = models.SlugField(unique=True, blank=True, null=True, help_text="Auto-generated slug for URLs")

    def __str__(self):
        return f"Special Service: {self.name}"  # افترض أن النموذج الأصلي يحتوي على حقل اسمه "name"
    
    
    def upload_to(self, filename):
        """Define the upload path for images using the slug (if applicable)."""
        return f"special_service_images/{self.slug}/{filename}"

    def generate_unique_slug(self, new_slug=None):
        """Generate a unique slug based on the service name."""
        if new_slug is not None:
            slug = new_slug
        else:
            slug = slugify(self.name)  # استخدام حقل name من Service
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

class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    appointment_date = models.DateField(null=True, blank=True)  # العميل يحددها بعد الدفع

    def __str__(self):
        return f"{self.user.username} - {self.service.name}"