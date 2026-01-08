# menu/models.py
from django.db import models
from django.utils import timezone

class Template(models.Model):
    """Predefined template designs"""
    name = models.CharField(max_length=100)  # classic, modern, elegant, etc.
    display_name = models.CharField(max_length=100)
    thumbnail = models.ImageField(upload_to='template_thumbs/')
    description = models.TextField()
    
    # Default styles for this template
    default_bg_color = models.CharField(max_length=7, default="#FFFFFF")
    default_text_color = models.CharField(max_length=7, default="#000000")
    default_accent_color = models.CharField(max_length=7, default="#FF6B6B")
    default_font = models.CharField(max_length=100, default="Arial")
    default_layout = models.CharField(max_length=50, default="vertical")  # vertical/horizontal
    
    def __str__(self):
        return self.display_name

class Menu(models.Model):
    """User's created menu"""
    template = models.ForeignKey(Template, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    template_name = models.CharField(max_length=200, blank=True, null=True)
    restaurant_name = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    
    # Customizable styles
    bg_color = models.CharField(max_length=7, default="#FFFFFF")
    text_color = models.CharField(max_length=7, default="#000000")
    accent_color = models.CharField(max_length=7, default="#FF6B6B")
    font_family = models.CharField(max_length=100, default="Arial")
    layout_style = models.CharField(max_length=50, default="vertical")
    spacing = models.IntegerField(default=10)  # px
    
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.title

class Category(models.Model):
    """Menu categories"""
    CATEGORY_TYPES = [
        ('STARTER', 'Starters'),
        ('MAIN', 'Main Course'),
        ('DESSERT', 'Desserts'),
        ('DRINK', 'Drinks'),
        ('OTHER', 'Other'),
    ]
    
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=CATEGORY_TYPES, default='OTHER')
    display_order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['display_order']
    
    def __str__(self):
        return self.name

class MenuItem(models.Model):
    """Individual menu items"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='menu_items/', blank=True, null=True)
    
    def __str__(self):
        return f"{self.name} - ${self.price}"


