# menu/views.py - COMPLETE WORKING VERSION
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from .models import Template, Menu, Category, MenuItem
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
import io
import json
from django.views.decorators.csrf import csrf_exempt

# ========== HOME PAGE ==========
def home(request):
    """
    Show template selection and saved menus
    """
    # Get all templates
    templates = Template.objects.all()
    
    # Get all saved menus
    saved_menus = Menu.objects.all().order_by('-created_at')
    
    # If no templates in database, create some default ones
    if not templates.exists():
        templates = [
            {
                'id': 1,
                'name': 'classic',
                'display_name': 'Classic Restaurant',
                'description': 'Elegant traditional design',
                'default_bg_color': '#F8F5E6',
                'default_text_color': '#3C2F2F',
                'default_accent_color': '#D4AF37',
                'default_font': 'Times New Roman',
            },
            {
                'id': 2,
                'name': 'modern',
                'display_name': 'Modern Minimal',
                'description': 'Clean contemporary design',
                'default_bg_color': '#FFFFFF',
                'default_text_color': '#333333',
                'default_accent_color': '#4CAF50',
                'default_font': 'Helvetica Neue',
            },
            {
                'id': 3,
                'name': 'dark',
                'display_name': 'Dark Premium',
                'description': 'Sophisticated dark theme',
                'default_bg_color': '#1A1A1A',
                'default_text_color': '#FFFFFF',
                'default_accent_color': '#FF6B6B',
                'default_font': 'Montserrat',
            },
            {
                'id': 4,
                'name': 'cafe',
                'display_name': 'Cozy Café',
                'description': 'Warm cafe-style menu',
                'default_bg_color': '#FFF9F0',
                'default_text_color': '#5D4037',
                'default_accent_color': '#A1887F',
                'default_font': 'Georgia',
            },
            {
                'id': 5,
                'name': 'elegant',
                'display_name': 'Elegant Fine Dining',
                'description': 'Luxurious premium design',
                'default_bg_color': '#F5F5F5',
                'default_text_color': '#212121',
                'default_accent_color': '#9C27B0',
                'default_font': 'Playfair Display',
            },
        ]
        
        # Convert to Template objects for template
        templates = [type('obj', (object,), t)() for t in templates]
    
    return render(request, 'home.html', {
        'templates': templates,
        'saved_menus': saved_menus
    })

# ========== EDITOR PAGE ==========
def editor(request, template_id):
    """
    Menu editor for selected template
    """
    try:
        # Try to get template from database
        template = Template.objects.get(id=template_id)
    except (Template.DoesNotExist, ValueError):
        # If template doesn't exist or ID is invalid, use defaults
        template_defaults = {
            1: {'name': 'classic', 'display_name': 'Classic Restaurant'},
            2: {'name': 'modern', 'display_name': 'Modern Minimal'},
            3: {'name': 'dark', 'display_name': 'Dark Premium'},
            4: {'name': 'cafe', 'display_name': 'Cozy Café'},
            5: {'name': 'elegant', 'display_name': 'Elegant Fine Dining'},
        }
        
        template_data = template_defaults.get(int(template_id), template_defaults[1])
        template = type('obj', (object,), {
            'id': template_id,
            'name': template_data['name'],
            'display_name': template_data['display_name'],
            'default_bg_color': '#F8F5E6',
            'default_text_color': '#3C2F2F',
            'default_accent_color': '#D4AF37',
            'default_font': 'Arial',
        })()
    
    if request.method == 'POST':
        # Create new menu
        menu = Menu.objects.create(
            template_name=template.name,
            title=request.POST.get('title', 'My Menu'),
            restaurant_name=request.POST.get('restaurant_name', ''),
            description=request.POST.get('description', ''),
            bg_color=request.POST.get('bg_color', template.default_bg_color),
            text_color=request.POST.get('text_color', template.default_text_color),
            accent_color=request.POST.get('accent_color', template.default_accent_color),
            font_family=request.POST.get('font_family', template.default_font),
            created_at=timezone.now()
        )
        
        # Create categories
        categories_data = [
            ('Starters', 'STARTER'),
            ('Main Course', 'MAIN'),
            ('Desserts', 'DESSERT'),
            ('Drinks', 'DRINK'),
        ]
        
        for i, (cat_name, cat_type) in enumerate(categories_data):
            category = Category.objects.create(
                menu=menu,
                name=cat_name,
                type=cat_type,
                display_order=i
            )
            
            # Add items for this category
            item_names = request.POST.getlist(f'items_{cat_type}_name[]')
            item_prices = request.POST.getlist(f'items_{cat_type}_price[]')
            item_descs = request.POST.getlist(f'items_{cat_type}_desc[]')
            
            for name, price, desc in zip(item_names, item_prices, item_descs):
                if name and price:
                    MenuItem.objects.create(
                        category=category,
                        name=name,
                        price=price,
                        description=desc
                    )
        
        # Redirect to preview page
        return redirect('preview', menu_id=menu.id)
    
    # For GET request, show editor form
    return render(request, 'editor.html', {
        'template': template,
        'category_types': [
            ('STARTER', 'Starters'),
            ('MAIN', 'Main Course'),
            ('DESSERT', 'Desserts'),
            ('DRINK', 'Drinks'),
        ]
    })

# ========== PREVIEW PAGE ==========
def preview(request, menu_id):
    """
    Preview the created menu
    """
    menu = get_object_or_404(Menu, id=menu_id)
    categories = menu.categories.all().order_by('display_order')
    
    return render(request, 'preview.html', {
        'menu': menu,
        'categories': categories
    })

# ========== PDF DOWNLOAD ==========
def download_pdf(request, menu_id):
    """
    Download menu as PDF
    """
    menu = get_object_or_404(Menu, id=menu_id)
    categories = menu.categories.all().order_by('display_order')
    
    # Create PDF in memory
    buffer = io.BytesIO()
    
    # Create the PDF object
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Set colors
    try:
        bg_color = colors.HexColor(menu.bg_color)
    except:
        bg_color = colors.white
    
    try:
        text_color = colors.HexColor(menu.text_color)
    except:
        text_color = colors.black
    
    try:
        accent_color = colors.HexColor(menu.accent_color)
    except:
        accent_color = colors.red
    
    # Draw background
    p.setFillColor(bg_color)
    p.rect(0, 0, width, height, fill=1, stroke=0)
    
    # Title
    p.setFont(menu.font_family, 24)
    p.setFillColor(accent_color)
    p.drawCentredString(width/2, height - 100, menu.title)
    
    # Restaurant name
    if menu.restaurant_name:
        p.setFont(menu.font_family, 16)
        p.setFillColor(text_color)
        p.drawCentredString(width/2, height - 130, menu.restaurant_name)
    
    # Description
    y_position = height - 180
    if menu.description:
        p.setFont(menu.font_family, 12)
        p.setFillColor(text_color)
        # Simple text wrapping
        words = menu.description.split()
        lines = []
        current_line = []
        current_width = 0
        
        for word in words:
            current_line.append(word)
            test_line = ' '.join(current_line)
            text_width = p.stringWidth(test_line, menu.font_family, 12)
            
            if text_width > width - 200:  # 100px margin on each side
                lines.append(' '.join(current_line[:-1]))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        for line in lines:
            p.drawCentredString(width/2, y_position, line)
            y_position -= 20
        
        y_position -= 20  # Extra space after description
    
    # Categories and items
    for category in categories:
        # Category title
        p.setFont(menu.font_family, 18)
        p.setFillColor(accent_color)
        p.drawString(100, y_position, category.name)
        y_position -= 30
        
        # Items in category
        p.setFont(menu.font_family, 12)
        p.setFillColor(text_color)
        
        for item in category.items.all():
            # Item name
            p.drawString(120, y_position, item.name)
            
            # Item price (right aligned)
            price_text = f"${item.price}"
            price_width = p.stringWidth(price_text, menu.font_family, 12)
            p.drawString(width - 120 - price_width, y_position, price_text)
            
            # Item description (smaller, indented)
            if item.description:
                p.setFont(menu.font_family, 10)
                p.drawString(140, y_position - 15, item.description)
                p.setFont(menu.font_family, 12)
                y_position -= 20
            
            y_position -= 30
            
            # New page if needed
            if y_position < 100:
                p.showPage()
                p.setFillColor(bg_color)
                p.rect(0, 0, width, height, fill=1, stroke=0)
                y_position = height - 100
    
    # Footer
    p.setFont(menu.font_family, 10)
    p.setFillColor(colors.gray)
    footer_text = f"Created with Smart Menu Creator • {menu.created_at.strftime('%B %d, %Y')}"
    p.drawCentredString(width/2, 50, footer_text)
    
    # Save PDF
    p.showPage()
    p.save()
    
    # Get PDF value from buffer
    buffer.seek(0)
    
    # Create HTTP response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{menu.title.replace(" ", "_")}_menu.pdf"'
    return response

# ========== IMAGE DOWNLOAD ==========
def download_image(request, menu_id):
    """
    Download menu as PNG image
    """
    menu = get_object_or_404(Menu, id=menu_id)
    
    # For now, return a simple response
    # In production, you would generate an actual image
    
    response = HttpResponse(
        f"<h1>{menu.title}</h1><p>Image download coming soon!</p>",
        content_type='text/html'
    )
    response['Content-Disposition'] = f'attachment; filename="{menu.title.replace(" ", "_")}_menu.html"'
    return response

# ========== SHARE MENU ==========
def share_menu(request, menu_id):
    """
    Generate shareable data
    """
    menu = get_object_or_404(Menu, id=menu_id)
    
    data = {
        'title': menu.title,
        'restaurant': menu.restaurant_name,
        'created': menu.created_at.strftime('%Y-%m-%d'),
        'preview_url': request.build_absolute_uri(f'/preview/{menu.id}/'),
        'download_url': request.build_absolute_uri(f'/download/pdf/{menu.id}/'),
    }
    
    return JsonResponse(data)

# ========== SAVE SETTINGS ==========
@csrf_exempt
def save_menu_settings(request, menu_id):
    """
    Save menu customization settings
    """
    if request.method == 'POST':
        menu = get_object_or_404(Menu, id=menu_id)
        
        try:
            data = json.loads(request.body)
            
            # Update colors if provided
            if 'bg_color' in data:
                menu.bg_color = data['bg_color']
            if 'text_color' in data:
                menu.text_color = data['text_color']
            if 'accent_color' in data:
                menu.accent_color = data['accent_color']
            
            menu.save()
            
            return JsonResponse({'status': 'success', 'message': 'Settings saved'})
        except:
            return JsonResponse({'status': 'error', 'message': 'Invalid data'}, status=400)
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

# ========== MY MENUS ==========
def my_menus(request):
    """
    Show all user's menus
    """
    saved_menus = Menu.objects.all().order_by('-created_at')
    return render(request, 'my_menus.html', {'saved_menus': saved_menus})

