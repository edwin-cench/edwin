from django.shortcuts import render, get_object_or_404, redirect
from .models import Recipe, Category, Rating
from django.contrib.auth.decorators import login_required
from .forms import RecipeForm, RatingForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

@login_required
def recipe_list(request):
    recipes = Recipe.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    return render(request, 'recipes/recipe_list.html', {
        'recipes': recipes,
        'categories': categories
    })


@login_required
def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    rating_form = RatingForm()
    user_rating = None
    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(user=request.user, recipe=recipe).first()
    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'rating_form': rating_form,
        'user_rating': user_rating,
    })

@login_required
def add_recipe(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm()
    return render(request, 'recipes/add_recipe.html', {'form': form})

@login_required
@require_POST
def rate_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    form = RatingForm(request.POST)
    if form.is_valid():
        rating, created = Rating.objects.update_or_create(
            user=request.user,
            recipe=recipe,
            defaults={'rating': form.cleaned_data['rating']}
        )
        # For AJAX requests, return JSON
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'average': recipe.average_rating(),
                'total_ratings': recipe.total_ratings(),
                'user_rating': rating.rating
            })
        messages.success(request, 'Your rating has been saved!')
    else:
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
        messages.error(request, 'Invalid rating.')
    
    return redirect('recipe_detail', pk=pk)

@login_required
@require_POST
def toggle_favorite(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.favorites.filter(id=request.user.id).exists():
        recipe.favorites.remove(request.user)
        favorited = False
    else:
        recipe.favorites.add(request.user)
        favorited = True
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'favorited': favorited, 'count': recipe.favorites.count()})
    return redirect('recipe_detail', pk=pk)

@login_required
def favorite_list(request):
    favorites = request.user.favorite_recipes.all()
    return render(request, 'recipes/favorites.html', {'favorites': favorites})