from django.db import models


class BannerPosition(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.SlugField(unique=True, help_text="e.g. home-top, home-middle")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Banner Position"
        verbose_name_plural = "Banner Positions"

    def __str__(self):
        return self.name


class Banner(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to="banners/")
    link = models.URLField(blank=True)


    position = models.CharField(max_length=100,blank=True,null=True)

    # order = models.PositiveIntegerField(
    #     help_text="Display order within the position"
    # )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.position.name}"
