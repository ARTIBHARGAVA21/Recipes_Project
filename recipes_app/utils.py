
import openpyxl
from django.db import transaction
from .models import Recipe, Ingredient, StepImage
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def handle_bulk_xlsx(file_obj, creator):
    wb = openpyxl.load_workbook(file_obj)
    ws = wb.active
    headers = [c.value for c in ws[1]]
    res = []
    with transaction.atomic():
        for row in ws.iter_rows(min_row=2, values_only=True):
            data = dict(zip(headers, row))
            title = data.get('title') or 'Untitled'
            recipe = Recipe.objects.create(
                creator=creator,
                title=title,
                description=data.get('description') or '',
                instructions=data.get('instructions') or '',
                prep_duration=int(data.get('prep_duration') or 0),
                cook_duration=int(data.get('cook_duration') or 0),
            )
            ingr = (data.get('ingredient_names') or '')
            for name in [n.strip() for n in ingr.split(';') if n and n.strip()]:
                ingredient, _ = Ingredient.objects.get_or_create(name=name)
                recipe.ingredients.add(ingredient)
            res.append(recipe.pk)
    return res

def render_recipe_pdf(recipe):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50
    c.setFont('Helvetica-Bold', 16)
    c.drawString(50, y, recipe.title)
    y -= 30
    c.setFont('Helvetica', 10)
    c.drawString(50, y, f"By: {recipe.creator.username}")
    y -= 20
    c.drawString(50, y, f"Prep: {recipe.prep_duration} min | Cook: {recipe.cook_duration} min")
    y -= 30
    c.setFont('Helvetica-Bold', 12)
    c.drawString(50, y, 'Ingredients:')
    y -= 20
    for ing in recipe.ingredients.all():
        c.setFont('Helvetica', 10)
        c.drawString(60, y, f"- {ing.name}")
        y -= 15
        if y < 80:
            c.showPage()
            y = height - 50
    y -= 10
    c.setFont('Helvetica-Bold', 12)
    c.drawString(50, y, 'Instructions:')
    y -= 20
    text = c.beginText(60, y)
    text.setFont('Helvetica', 10)
    for line in (recipe.instructions or '').splitlines():
        text.textLine(line)
        if text.getY() < 80:
            c.drawText(text)
            c.showPage()
            text = c.beginText(60, height - 50)
            text.setFont('Helvetica', 10)
    c.drawText(text)
    c.save()
    buffer.seek(0)
    return buffer
