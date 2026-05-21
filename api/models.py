from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название")
    parent = models.ForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='children',
        verbose_name="Родительское подразделение"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Подразделение"
        verbose_name_plural = "Подразделения"
        ordering = ['-created_at']

    def __str__(self):
        return self.name

class Employee(models.Model):
    department = models.ForeignKey(
        Department, 
        on_delete=models.CASCADE, 
        related_name='employees',
        verbose_name="Подразделение"
    )
    full_name = models.CharField(max_length=255, verbose_name="ФИО")
    position = models.CharField(max_length=255, verbose_name="Должность")
    hired_at = models.DateField(null=True, blank=True, verbose_name="Дата найма")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ['-created_at']

    def __str__(self):
        return self.full_name
