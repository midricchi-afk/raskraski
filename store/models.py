from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):
    CURRENCY_CHOICES = [
        ("EUR", "Евро (EUR)"),
        ("USD", "Доллар США (USD)"),
    ]

    title = models.CharField('\u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u043a\u043d\u0438\u0433\u0438', max_length=120)
    audience = models.CharField('\u0414\u043b\u044f \u043a\u043e\u0433\u043e', max_length=80, blank=True)
    description = models.TextField('\u041e\u043f\u0438\u0441\u0430\u043d\u0438\u0435')
    details = models.TextField('\u041f\u043e\u0434\u0440\u043e\u0431\u043d\u0430\u044f \u0438\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f', blank=True)
    cover = models.ImageField('\u041e\u0431\u043b\u043e\u0436\u043a\u0430 \u043a\u043d\u0438\u0433\u0438', upload_to="covers", blank=True)
    pdf = models.FileField('PDF-\u0444\u0430\u0439\u043b \u043a\u043d\u0438\u0433\u0438', upload_to="pdfs", blank=True)
    price = models.DecimalField('\u0426\u0435\u043d\u0430 \u043a\u043d\u0438\u0433\u0438', max_digits=6, decimal_places=2, default="6.00")
    pdf_price = models.DecimalField('\u0426\u0435\u043d\u0430 PDF', max_digits=6, decimal_places=2, default="3.00")
    currency = models.CharField('\u0412\u0430\u043b\u044e\u0442\u0430 \u0446\u0435\u043d\u044b', max_length=3, choices=CURRENCY_CHOICES, default="USD")
    payhip_url = models.URLField('\u0421\u0441\u044b\u043b\u043a\u0430 \u043d\u0430 \u043f\u043e\u043a\u0443\u043f\u043a\u0443 PDF / Gumroad URL', blank=True)
    amazon_url = models.URLField('\u0421\u0441\u044b\u043b\u043a\u0430 \u043d\u0430 Amazon', blank=True)
    is_active = models.BooleanField('\u041f\u043e\u043a\u0430\u0437\u044b\u0432\u0430\u0442\u044c \u043d\u0430 \u0441\u0430\u0439\u0442\u0435', default=True)
    position = models.PositiveSmallIntegerField('\u041f\u043e\u0440\u044f\u0434\u043e\u043a', default=0)

    class Meta:
        verbose_name = '\u041a\u043d\u0438\u0433\u0430'
        verbose_name_plural = '\u041a\u043d\u0438\u0433\u0438 \u0434\u043b\u044f \u043f\u0440\u043e\u0434\u0430\u0436\u0438'
        ordering = ["position", "title"]

    def __str__(self):
        return self.title

    @property
    def currency_symbol(self):
        return "$" if self.currency == "USD" else "\u20ac"


class ProductPreview(models.Model):
    product = models.ForeignKey(Product, related_name="previews", on_delete=models.CASCADE, verbose_name='\u041a\u043d\u0438\u0433\u0430')
    image = models.ImageField('\u0424\u043e\u0442\u043e \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u044b \u0434\u043b\u044f \u043f\u0440\u0435\u0432\u044c\u044e', upload_to="previews")
    position = models.PositiveSmallIntegerField('\u041f\u043e\u0440\u044f\u0434\u043e\u043a', default=0)

    class Meta:
        verbose_name = '\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433\u0438'
        verbose_name_plural = '\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u044b \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433'
        ordering = ["position"]


class FreePack(models.Model):
    title = models.CharField('\u041d\u0430\u0437\u0432\u0430\u043d\u0438\u0435 \u0431\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u043e\u0439 PDF-\u043a\u043d\u0438\u0433\u0438', max_length=120)
    audience = models.CharField('\u0414\u043b\u044f \u043a\u043e\u0433\u043e', max_length=80)
    description = models.TextField('\u041e\u043f\u0438\u0441\u0430\u043d\u0438\u0435')
    details = models.TextField('\u041f\u043e\u0434\u0440\u043e\u0431\u043d\u0430\u044f \u0438\u043d\u0444\u043e\u0440\u043c\u0430\u0446\u0438\u044f', blank=True)
    cover = models.ImageField('\u0424\u043e\u0442\u043e \u043e\u0431\u043b\u043e\u0436\u043a\u0438', upload_to="free-packs", blank=True)
    pdf = models.FileField('PDF-\u0444\u0430\u0439\u043b \u0434\u043b\u044f \u0441\u043a\u0430\u0447\u0438\u0432\u0430\u043d\u0438\u044f', upload_to="free-pdfs", blank=True)
    pdf_data = models.BinaryField(blank=True, null=True, editable=False)
    pdf_filename = models.CharField(max_length=255, blank=True, editable=False)
    is_active = models.BooleanField('\u041f\u043e\u043a\u0430\u0437\u044b\u0432\u0430\u0442\u044c \u043d\u0430 \u0441\u0430\u0439\u0442\u0435', default=True)

    @property
    def has_pdf_file(self):
        return bool(self.pdf_data or self.pdf)

    class Meta:
        verbose_name = '\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u0430\u044f \u043a\u043d\u0438\u0433\u0430 PDF'
        verbose_name_plural = '\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u044b\u0435 \u043a\u043d\u0438\u0433\u0438 PDF'

    def __str__(self):
        return self.title


class FreePackPreview(models.Model):
    free_pack = models.ForeignKey(
        FreePack,
        related_name="previews",
        on_delete=models.CASCADE,
        verbose_name='\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u0430\u044f PDF-\u043a\u043d\u0438\u0433\u0430',
    )
    image = models.ImageField('\u0424\u043e\u0442\u043e \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u044b', upload_to="free-pack-previews")
    position = models.PositiveSmallIntegerField('\u041f\u043e\u0440\u044f\u0434\u043e\u043a', default=0)

    class Meta:
        verbose_name = '\u0424\u043e\u0442\u043e \u043f\u0440\u0435\u0432\u044c\u044e PDF-\u043a\u043d\u0438\u0433\u0438'
        verbose_name_plural = '\u0424\u043e\u0442\u043e \u043f\u0440\u0435\u0432\u044c\u044e PDF-\u043a\u043d\u0438\u0433'
        ordering = ["position"]


class HomepageVisuals(models.Model):
    header_banner = models.ImageField(
        'Шапка сайта',
        upload_to='homepage',
        blank=True,
        help_text='При загрузке новой шапки анимация листьев, цветка и пазла отключится. Останутся капли и улитка без теней. Чтобы вернуть исходный дизайн, удалите загруженный файл.',
    )
    free_preview_one = models.ImageField(
        '\u0424\u043e\u0442\u043e-\u043f\u0440\u0435\u0432\u044c\u044e \u0431\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u043e\u0433\u043e \u0431\u043b\u043e\u043a\u0430 1', upload_to='homepage', blank=True
    )
    free_preview_two = models.ImageField(
        '\u0424\u043e\u0442\u043e-\u043f\u0440\u0435\u0432\u044c\u044e \u0431\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u043e\u0433\u043e \u0431\u043b\u043e\u043a\u0430 2', upload_to='homepage', blank=True
    )
    book_preview_one = models.ImageField(
        '\u041f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433\u0438 1', upload_to='homepage', blank=True
    )
    book_preview_two = models.ImageField(
        '\u041f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433\u0438 2', upload_to='homepage', blank=True
    )

    class Meta:
        verbose_name = '\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u044b\u0439 \u0431\u043b\u043e\u043a \u0438 \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433'
        verbose_name_plural = '\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u044b\u0439 \u0431\u043b\u043e\u043a \u0438 \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433'

    def __str__(self):
        return "Homepage image settings"


class Article(models.Model):
    title = models.CharField('Заголовок статьи', max_length=180)
    slug = models.SlugField('Адрес страницы', unique=True)
    excerpt = models.TextField('Короткое описание')
    body = models.TextField('Текст статьи')
    featured_image = models.ImageField('Главная картинка', upload_to="articles", blank=True)
    published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'

    def __str__(self):
        return self.title


class Subscriber(models.Model):
    email = models.EmailField('E-mail', unique=True)
    consent = models.BooleanField('Согласие получать письма', default=False)
    pack = models.ForeignKey(FreePack, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Бесплатный набор')
    created_at = models.DateTimeField('Дата подписки', auto_now_add=True)

    class Meta:
        verbose_name = 'Подписчик'
        verbose_name_plural = 'Подписчики'


class SiteVisit(models.Model):
    session_key = models.CharField(max_length=64, blank=True)
    path = models.CharField(max_length=255, default='/')
    created_at = models.DateTimeField('Дата посещения', auto_now_add=True)

    class Meta:
        verbose_name = 'Посещение сайта'
        verbose_name_plural = 'Посещения сайта'


class PdfDownload(models.Model):
    pack = models.ForeignKey(FreePack, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Бесплатный набор')
    email = models.EmailField('E-mail')
    created_at = models.DateTimeField('Дата скачивания', auto_now_add=True)

    class Meta:
        verbose_name = 'Скачивание PDF'
        verbose_name_plural = 'Скачивания PDF'


class NewsletterCampaign(models.Model):
    subject = models.CharField('Тема письма', max_length=200)
    body = models.TextField('Текст письма')
    attachment = models.FileField('Файл (PDF или JPG)', upload_to='newsletters', blank=True)
    recipients = models.ManyToManyField(
        Subscriber,
        blank=True,
        verbose_name='Выбрать подписчиков (если никого не выбирать — отправится всем)',
    )
    sent_count = models.PositiveIntegerField('Отправлено получателям', default=0, editable=False)
    sent_at = models.DateTimeField('Дата отправки', null=True, blank=True, editable=False)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Рассылка писем'
        verbose_name_plural = 'Рассылка писем'
        ordering = ['-created_at']

    def __str__(self):
        return self.subject


class Review(models.Model):
    author_name = models.CharField('Имя', max_length=80)
    rating = models.PositiveSmallIntegerField('Оценка (1–5)', default=5)
    text = models.TextField('Отзыв')
    is_published = models.BooleanField('Опубликован на сайте', default=False)
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} ({self.rating}/5)"


class Purchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="purchases", verbose_name='Пользователь')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='\u041a\u043d\u0438\u0433\u0430')
    created_at = models.DateTimeField('Дата покупки', auto_now_add=True)

    class Meta:
        verbose_name = 'Покупка'
        verbose_name_plural = 'Покупки'

    def __str__(self):
        return f"{self.user.username} — {self.product.title}"


class Order(models.Model):
    contact_method = models.CharField(
        'Способ связи',
        max_length=10,
        choices=[('email', 'Электронная почта'), ('whatsapp', 'WhatsApp')],
        default='email',
    )
    whatsapp = models.CharField('Номер WhatsApp', max_length=32, blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders", verbose_name='Пользователь')
    email = models.EmailField('Email для подтверждения', blank=True)
    total = models.DecimalField('Сумма', max_digits=8, decimal_places=2, default="0.00")
    currency = models.CharField('\u0412\u0430\u043b\u044e\u0442\u0430', max_length=3, choices=Product.CURRENCY_CHOICES, default="EUR")
    created_at = models.DateTimeField('Дата заказа', auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f"Заказ №{self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE, verbose_name='Заказ')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name='\u041a\u043d\u0438\u0433\u0430')
    quantity = models.PositiveSmallIntegerField('Количество', default=1)
    price = models.DecimalField('Цена', max_digits=6, decimal_places=2)

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
