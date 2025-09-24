from django.db import models
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.URLField(blank=True, null=True)
    featured = models.BooleanField(default=False)
    product_count = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
        self.product_count = self.product_set.count()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    discount = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # Percentage
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    brand = models.CharField(max_length=100, blank=True)
    condition = models.CharField(max_length=50, choices=[('new', 'New'), ('refurbished', 'Refurbished'), ('used', 'Used')])
    warranty = models.CharField(max_length=100, blank=True)
    stock = models.IntegerField(default=0)
    images = models.JSONField(default=list)  # List of Cloudinary URLs
    rating = models.FloatField(default=0.0)
    review_count = models.IntegerField(default=0)
    tags = models.JSONField(default=list)  # List of strings
    features = models.JSONField(default=list)  # List of strings
    in_stock = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    best_seller = models.BooleanField(default=False)
    on_sale = models.BooleanField(default=False)
    seo_title = models.CharField(max_length=255, blank=True)
    seo_description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        self.in_stock = self.stock > 0
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    


from django.db import models

# products/models.py
from django.db import models

class HeroBanner(models.Model):
    title = models.CharField(max_length=255, default="New Collection")
    subtitle = models.CharField(max_length=500, default="Check out our latest arrivals")
    images = models.JSONField(default=list)  # Store Cloudinary URLs
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)  # ✅ Auto set when created
    updated_at = models.DateTimeField(auto_now=True)      # ✅ Auto update when saved

    def __str__(self):
        return f"Hero Banner #{self.id}"


