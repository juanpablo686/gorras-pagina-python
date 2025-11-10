from django import template

register = template.Library()

@register.filter(name='cop')
def cop(value):
    try:
        num = float(value)
    except (TypeError, ValueError):
        return value
    # formato COP con separador de miles y sin símbolo $ repetido
    return f"COP {num:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
