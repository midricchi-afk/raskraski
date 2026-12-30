import mimetypes
from django.conf import settings
from django.contrib import admin, messages
from django.core.mail import EmailMessage
from django import forms
from django.contrib.auth.models import Group, User
from django.utils import timezone
from .models import Article, FreePack, FreePackPreview, HomepageVisuals, NewsletterCampaign, Order, OrderItem, Product, ProductPreview, Purchase, Review, Subscriber


class PDFUploadFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pdf'].widget.input_text = 'Загрузить PDF-файл'
        self.fields['pdf'].label = 'PDF-файл книги'


class ProductAdminForm(PDFUploadFormMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'payhip_url' in self.fields:
            self.fields['payhip_url'].label = 'Ссылка на покупку PDF / Gumroad URL'
            self.fields['payhip_url'].help_text = 'Укажите ссылку Gumroad для покупки PDF. Если оставить пустым, подставится стандартная ссылка Gumroad для этой книги.'

    class Meta:
        model = Product
        fields = '__all__'


class FreePackAdminForm(PDFUploadFormMixin, forms.ModelForm):
    class Meta:
        model = FreePack
        fields = '__all__'

admin.site.site_header = 'Панель управления магазином'
admin.site.site_title = 'Администрирование Puzzle Garden'
admin.site.index_title = 'Управление сайтом'


class ProductPreviewInline(admin.TabularInline):
    model = ProductPreview
    extra = 8
    verbose_name = 'Картинка внутри книги'
    verbose_name_plural = 'Картинки внутри книги (до 4 штук)'


class FreePackPreviewInline(admin.TabularInline):
    model = FreePackPreview
    extra = 8
    verbose_name = '\u0424\u043e\u0442\u043e \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u044b PDF-\u043a\u043d\u0438\u0433\u0438'
    verbose_name_plural = '\u0424\u043e\u0442\u043e \u0441\u0442\u0440\u0430\u043d\u0438\u0446 PDF-\u043a\u043d\u0438\u0433\u0438 (\u0434\u043e 8 \u0448\u0442\u0443\u043a)'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    list_display = ("title", "audience", "price", "pdf_price", "currency", "is_active", "position")
    list_editable = ("price", "pdf_price", "currency", "is_active", "position")
    list_filter = ("is_active", "audience")
    search_fields = ("title", "description", "details")
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'audience', 'description', 'is_active', 'position')
        }),
        ('Файлы и обложка', {
            'fields': ('cover', 'pdf')
        }),
        ('Цена и ссылки', {
            'fields': ('price', 'payhip_url', 'amazon_url')
        }),
    )
    inlines = [ProductPreviewInline]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

ProductPreviewInline.verbose_name = '\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u0434\u043b\u044f \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433\u0438'
ProductPreviewInline.verbose_name_plural = '\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u044b \u0434\u043b\u044f \u043f\u0440\u0435\u0432\u044c\u044e \u043a\u043d\u0438\u0433\u0438 (\u0434\u043e 4 \u0438\u0437\u043e\u0431\u0440\u0430\u0436\u0435\u043d\u0438\u0439)'
ProductPreviewInline.verbose_name_plural = ProductPreviewInline.verbose_name_plural.replace('4', '8')
ProductAdmin.fieldsets = (
    ('НЕ ТРОГАЙТЕ ЭТО, ЕСЛИ НЕ ХОТИТЕ СДЕЛАТЬ ЕЩЁ ОДИН БЛОК НА САЙТЕ!', {
        'fields': ('title', 'audience', 'description', 'details', 'is_active', 'position'),
        'description': 'ВНИМАНИЕ: создание новой книги здесь добавит ещё один отдельный блок на главную страницу. Если нужно просто загрузить бесплатный PDF к существующей книге — перейдите в раздел «Бесплатные книги PDF».',
    }),
    ('\u041e\u0431\u043b\u043e\u0436\u043a\u0430, \u0444\u043e\u0442\u043e \u0441\u0442\u0440\u0430\u043d\u0438\u0446 \u0438 PDF-\u0444\u0430\u0439\u043b', {
        'fields': ('cover', 'pdf'),
    }),
    ('\u0426\u0435\u043d\u0430 \u0438 \u0441\u0441\u044b\u043b\u043a\u0438 \u0434\u043b\u044f \u043f\u043e\u043a\u0443\u043f\u043a\u0438', {
        'fields': ('price', 'pdf_price', 'currency', 'payhip_url', 'amazon_url'),
    }),
)


@admin.register(HomepageVisuals)
class HomepageVisualsAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Поменять картинку шапки сайта', {
            'fields': ('header_banner',),
            'description': (
                'Рекомендуемый размер картинки для шапки: 1920 × 500 px (ширина 1600–2400 px, высота 450–600 px, '
                'горизонтальный формат ~4:1, PNG/WebP/JPG). '
                'При замене останутся только капли и улитка; листья, цветок, пазл и тени будут отключены. '
                'Удалите файл, чтобы вернуть стандартную анимированную шапку.'
            ),
        }),
        ('\u0411\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u044b\u0439 \u0431\u043b\u043e\u043a \u2014 \u0444\u043e\u0442\u043e\u0433\u0440\u0430\u0444\u0438\u0438-\u043f\u0440\u0435\u0432\u044c\u044e', {
            'fields': ('free_preview_one', 'free_preview_two'),
            'description': '\u0424\u043e\u0442\u043e\u0433\u0440\u0430\u0444\u0438\u0438 \u0440\u044f\u0434\u043e\u043c \u0441 \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435\u043c \u043d\u0430 \u0433\u043b\u0430\u0432\u043d\u043e\u0439 \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u0435.',
        }),
        ('\u041a\u043d\u0438\u0433\u0438 \u2014 \u043a\u0430\u0440\u0442\u0438\u043d\u043a\u0438 \u0432 \u0433\u043b\u0430\u0432\u043d\u043e\u043c \u043f\u0440\u0435\u0432\u044c\u044e', {
            'fields': ('book_preview_one', 'book_preview_two'),
            'description': '\u0418\u0437\u043e\u0431\u0440\u0430\u0436\u0435\u043d\u0438\u044f \u043a\u043d\u0438\u0433 \u0432 \u043f\u0440\u0430\u0432\u043e\u043c \u0431\u043b\u043e\u043a\u0435 \u0433\u043b\u0430\u0432\u043d\u043e\u0439 \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u044b.',
        }),
    )

    def has_add_permission(self, request):
        return not HomepageVisuals.objects.exists()

@admin.register(FreePack)
class FreePackAdmin(admin.ModelAdmin):
    form = FreePackAdminForm
    list_display = ("title", "has_pdf")
    readonly_fields = ("title",)
    fieldsets = (
        ('ЗАГРУЗИТЬ PDF К СУЩЕСТВУЮЩЕЙ КНИГЕ', {
            'fields': ('title', 'pdf'),
            'description': 'Выберите файл PDF для этой книги и нажмите «Сохранить» — он автоматически привяжется к кнопке «Скачать бесплатный PDF».',
        }),
    )

    @admin.display(boolean=True, description='PDF загружен')
    def has_pdf(self, obj):
        return obj.has_pdf_file

    def save_model(self, request, obj, form, change):
        uploaded_pdf = request.FILES.get('pdf')
        if uploaded_pdf is not None:
            uploaded_pdf.seek(0)
            obj.pdf_data = uploaded_pdf.read()
            obj.pdf_filename = uploaded_pdf.name
            uploaded_pdf.seek(0)
        elif 'pdf' in form.changed_data and not obj.pdf:
            obj.pdf_data = None
            obj.pdf_filename = ''
        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


FreePackAdmin.inlines = [FreePackPreviewInline]


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "published")
    list_editable = ("published",)
    list_filter = ("published",)
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "pack", "consent", "created_at")
    list_filter = ("consent", "pack")
    search_fields = ("email",)


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ("user", "product", "created_at")
    list_filter = ("product",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'contact_method', 'email', 'whatsapp', 'total', 'currency', 'created_at')
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)
    inlines = [OrderItemInline]


@admin.register(NewsletterCampaign)
class NewsletterCampaignAdmin(admin.ModelAdmin):
    list_display = ('subject', 'sent_count', 'sent_at', 'created_at')
    readonly_fields = ('sent_count', 'sent_at', 'created_at')
    filter_horizontal = ('recipients',)
    fieldsets = (
        ('НОВАЯ РАССЫЛКА ПОДПИСЧИКАМ', {
            'fields': ('subject', 'body', 'attachment', 'recipients'),
            'description': (
                'Заполните тему, текст письма и при необходимости прикрепите PDF или JPG. '
                'Можно выбрать конкретных подписчиков или оставить список пустым — тогда письмо уйдёт всем.'
            ),
        }),
        ('Статус отправки', {
            'fields': ('sent_count', 'sent_at', 'created_at'),
        }),
    )

    def save_model(self, request, obj, form, change):
        uploaded_file = request.FILES.get('attachment')
        attachment_name = uploaded_file.name if uploaded_file else ''
        attachment_bytes = None
        attachment_type = None
        if uploaded_file is not None:
            uploaded_file.seek(0)
            attachment_bytes = uploaded_file.read()
            attachment_type = mimetypes.guess_type(attachment_name)[0] or 'application/octet-stream'
            uploaded_file.seek(0)

        super().save_model(request, obj, form, change)

        if not obj.sent_at:
            selected = form.cleaned_data.get('recipients')
            if selected and selected.exists():
                recipients = list(selected.exclude(email='').values_list('email', flat=True))
            else:
                recipients = list(
                    Subscriber.objects.filter(consent=True)
                    .exclude(email='')
                    .values_list('email', flat=True)
                )
            sent = 0
            errors = []
            for recipient in recipients:
                msg = EmailMessage(
                    subject=obj.subject,
                    body=obj.body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[recipient],
                )
                if attachment_bytes is not None:
                    msg.attach(attachment_name, attachment_bytes, attachment_type)
                elif obj.attachment:
                    obj.attachment.open('rb')
                    try:
                        mime = mimetypes.guess_type(obj.attachment.name)[0] or 'application/octet-stream'
                        msg.attach(obj.attachment.name.split('/')[-1], obj.attachment.read(), mime)
                    finally:
                        obj.attachment.close()
                try:
                    msg.send(fail_silently=False)
                    sent += 1
                except Exception as exc:
                    errors.append(f'{recipient}: {exc}')

            obj.sent_count = sent
            obj.sent_at = timezone.now()
            obj.save(update_fields=['sent_count', 'sent_at'])
            if sent:
                messages.success(request, f'Рассылка отправлена {sent} подписчикам.')
            if errors:
                messages.error(request, 'Ошибка отправки: ' + '; '.join(errors[:3]))


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'rating', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('is_published', 'rating')
    search_fields = ('author_name', 'text')


admin.site.site_header = '\u041f\u0430\u043d\u0435\u043b\u044c \u0443\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u044f \u043c\u0430\u0433\u0430\u0437\u0438\u043d\u043e\u043c'
admin.site.site_title = '\u0410\u0434\u043c\u0438\u043d\u0438\u0441\u0442\u0440\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435 Puzzle Garden'
admin.site.index_title = '\u0423\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u0435 \u0441\u0430\u0439\u0442\u043e\u043c'
User._meta.verbose_name = '\u041f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u044c \u0441\u0430\u0439\u0442\u0430'
User._meta.verbose_name_plural = '\u041f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u0435\u043b\u0438 \u0441\u0430\u0439\u0442\u0430'
Group._meta.verbose_name = '\u0413\u0440\u0443\u043f\u043f\u0430 \u0434\u043e\u0441\u0442\u0443\u043f\u0430'
Group._meta.verbose_name_plural = '\u0413\u0440\u0443\u043f\u043f\u044b \u0434\u043e\u0441\u0442\u0443\u043f\u0430'

User._meta.verbose_name = 'Пользователь сайта'
User._meta.verbose_name_plural = 'Пользователи сайта'
Group._meta.verbose_name = 'Группа доступа'
Group._meta.verbose_name_plural = 'Группы доступа'
