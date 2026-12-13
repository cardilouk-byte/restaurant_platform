def handler404(request, exception=None):
    """Page 404 personnalisée (template rendu automatiquement par Django)."""
    from django.shortcuts import render

    return render(request, "errors/404.html", status=404)


def handler500(request):
    from django.shortcuts import render

    return render(request, "errors/500.html", status=500)
