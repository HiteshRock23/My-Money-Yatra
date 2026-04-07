"""
Models for the expenses application.
"""
from decimal import Decimal
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator

User = get_user_model()


class Category(models.Model):
    """Model representing an expense category."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name_plural = "Categories"


class Expense(models.Model):
    """Model representing a user expense."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True
    )
    description = models.TextField()
    recipient = models.CharField(max_length=200, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.date.strftime('%Y-%m-%d')}"


class SavingsGoal(models.Model):
    """Model representing a user's savings goal."""
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, default='My Savings Goal')
    target_amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    current_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField()
    achieved = models.BooleanField(default=False)
    priority = models.CharField(
        max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM'
    )
    picture = models.ImageField(
        upload_to='goal_pictures/', blank=True, null=True
    )
    why_it_matters = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username}'s Goal - {self.title}"


class Balance(models.Model):
    """Model representing a user's balance."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    initial_amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    current_amount = models.DecimalField(max_digits=10, decimal_places=2)
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Balance - {self.current_amount}"


class Achievement(models.Model):
    """Model representing a user's achievement."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    goal = models.ForeignKey(SavingsGoal, on_delete=models.CASCADE)
    medal_type = models.CharField(max_length=50)
    date_achieved = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        date_str = self.date_achieved.strftime('%Y-%m-%d')
        return f"{self.user.username} - {self.medal_type} - {date_str}"


class IncomeCategory(models.Model):
    """Model representing an income category."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return str(self.name)

    class Meta:
        verbose_name_plural = "Income Categories"


class Income(models.Model):
    """Model representing a user income."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    category = models.ForeignKey(
        IncomeCategory, on_delete=models.SET_NULL, null=True
    )
    description = models.TextField()
    source = models.CharField(max_length=200, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        date_str = self.date.strftime('%Y-%m-%d')
        return f"{self.user.username} - {self.amount} - {date_str}"


class GoalContribution(models.Model):
    """Model representing a contribution towards a goal."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    goal = models.ForeignKey(SavingsGoal, on_delete=models.CASCADE)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        date_str = self.date.strftime('%Y-%m-%d')
        return f"{self.user.username} - {self.amount} - {date_str}"

    def save(self, *args, **kwargs):
        # Update the goal's current amount when a contribution is made
        self.goal.current_amount += self.amount
        if self.goal.current_amount >= self.goal.target_amount:
            self.goal.achieved = True
        self.goal.save()
        super().save(*args, **kwargs)


class Feedback(models.Model):
    """Model representing user feedback."""
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        user_str = self.user.username if self.user else 'Anonymous'
        return f"Feedback from {user_str} at {self.submitted_at:%Y-%m-%d %H:%M}"

# class Profile(models.Model):
#     user = models.OneToOneField(User, on_delete=models.CASCADE)
#     image = models.ImageField(default='default.jpg', upload_to='profile_pics')

#     def __str__(self):
#         return f'{self.user.username} Profile'

# @receiver(post_save, sender=User)
# def create_user_profile(sender, instance, created, **kwargs):
#     if created:
#         Profile.objects.create(user=instance)

# @receiver(post_save, sender=User)
# def save_user_profile(sender, instance, **kwargs):
#     instance.profile.save()
