from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import TodoList, Item

class TodoListForm(forms.ModelForm):
    class Meta:
        model = TodoList
        fields = ["name"]

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ["text", "due_date"]
        widgets = {
            "due_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.today = timezone.localdate()
        self.previous_due_date = self.instance.due_date if self.instance.pk else None
        if not self.previous_due_date or self.previous_due_date >= self.today:
            self.fields["due_date"].widget.attrs["min"] = self.today.isoformat()

    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]
        if due_date and due_date < self.today and due_date != self.previous_due_date:
            raise forms.ValidationError("Choose today or a future date.")
        return due_date


class ShareListForm(forms.Form):
    email = forms.EmailField(label="Account email", max_length=254)

    def clean_email(self):
        user_model = get_user_model()
        try:
            return user_model.objects.get_by_natural_key(self.cleaned_data["email"])
        except user_model.DoesNotExist:
            raise forms.ValidationError("Enter the email of an existing Cadre Todo account.")
