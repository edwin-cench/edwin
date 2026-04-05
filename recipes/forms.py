from django import forms
from .models import Recipe, Rating

class RecipeForm(forms.ModelForm):
    new_category = forms.CharField(
        max_length=100,
        required=False,
        label="Or add a new category",
        help_text="If category doesn't exist, you can create a new one here."
    )

    class Meta:
        model = Recipe
        fields = ['title', 'ingredients', 'steps', 'category', 'image']
        widgets = {
            'ingredients': forms.Textarea(attrs={'rows': 5}),
            'steps': forms.Textarea(attrs={'rows': 8}),
        }

    def save(self, commit=True):
        instance = super().save(commit=False)
        new_cat = self.cleaned_data.get('new_category')
        if new_cat:
            from .models import Category
            category, _ = Category.objects.get_or_create(name=new_cat.capitalize())
            instance.category = category
        if commit:
            instance.save()
            self.save_m2m()
        return instance

class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ['rating']
        widgets = {
            'rating': forms.Select(choices=[(i, f"{i} star{'s' if i>1 else ''}") for i in range(1,6)])
        }