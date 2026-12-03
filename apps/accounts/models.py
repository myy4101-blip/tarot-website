"""
accounts/models.py —— 自定义用户模型
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """自定义用户管理器，支持 create_superuser"""

    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('用户名不能为空')
        user = self.model(username=username, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        if not extra_fields.get('is_staff'):
            raise ValueError('超级用户必须 is_staff=True')
        if not extra_fields.get('is_superuser'):
            raise ValueError('超级用户必须 is_superuser=True')
        return self.create_user(username, password, **extra_fields)


class User(AbstractUser):
    """
    自定义用户模型
    - 继承 AbstractUser，保留 username、password、groups、user_permissions 等
    - 新增 nickname、avatar、bio、phone、email 重写等
    """
    nickname = models.CharField(max_length=30, blank=True, default='', verbose_name='昵称')
    avatar = models.CharField(max_length=500, blank=True, default='', verbose_name='头像 URL')
    bio = models.TextField(blank=True, default='', verbose_name='个人简介')

    # 时间戳
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='注册时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    objects = UserManager()

    class Meta:
        db_table = 'user'
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return self.username

    @property
    def display_name(self):
        return self.nickname or self.username

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar
        # 默认头像：根据用户名首字符生成占位
        return f'https://ui-avatars.com/api/?name={self.username[0] if self.username else "?"}&background=d4b66a&color=0a0818'
