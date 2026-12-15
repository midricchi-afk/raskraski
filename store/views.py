from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import FileResponse, Http404
from django.core.mail import send_mail
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import Q
from decimal import Decimal
import io
import re

from .models import Article, FreePack, HomepageVisuals, Order, OrderItem, PdfDownload, Product, Purchase, Review, SiteVisit, Subscriber


def home(request):
    if not request.session.get("visited_home"):
        if not request.session.session_key:
            request.session.save()
        SiteVisit.objects.create(session_key=request.session.session_key or "", path=request.path)
        request.session["visited_home"] = True

    free_packs = FreePack.objects.filter(is_active=True)
    kitten_free_pack = free_packs.filter(
        Q(audience__icontains="4–8")
        | Q(audience__icontains="4-8")
        | Q(title__icontains="kitten")
        | Q(title__icontains="котят")
    ).first()
    kitten_product = Product.objects.filter(
        Q(audience__icontains="4–8")
        | Q(audience__icontains="4-8")
        | Q(title__icontains="kittens")
        | Q(title__icontains="котят"),
        is_active=True,
    ).first()
    logic_paths_free_pack = free_packs.filter(
        Q(audience__icontains="3–5")
        | Q(audience__icontains="3-5")
        | Q(title__icontains="logic")
        | Q(title__icontains="дорожк")
    ).first()
    logic_paths_product = Product.objects.filter(
        Q(audience__icontains="3–5")
        | Q(audience__icontains="3-5")
        | Q(title__icontains="logic")
        | Q(title__icontains="дорожк"),
        is_active=True,
    ).first()
    cat_shape_product = Product.objects.filter(
        Q(audience__icontains="продвинутый")
        | Q(audience__icontains="advanced")
        | Q(title__icontains="maze")
        | Q(title__icontains="лабиринт")
        | Q(title__icontains="кошек"),
        is_active=True,
    ).first()
    cat_shape_free_pack = free_packs.filter(
        Q(audience__icontains="продвинутый")
        | Q(audience__icontains="advanced")
        | Q(title__icontains="maze")
        | Q(title__icontains="лабиринт")
        | Q(title__icontains="кошек")
    ).first()
    if kitten_free_pack:
        free_packs = free_packs.exclude(pk=kitten_free_pack.pk)
    if logic_paths_free_pack:
        free_packs = free_packs.exclude(pk=logic_paths_free_pack.pk)
    if cat_shape_free_pack:
        free_packs = free_packs.exclude(pk=cat_shape_free_pack.pk)

    return render(request, "store/home.html", {
        "free_packs": free_packs,
        "kitten_free_pack": kitten_free_pack,
        "kitten_product": kitten_product,
        "logic_paths_free_pack": logic_paths_free_pack,
        "logic_paths_product": logic_paths_product,
        "cat_shape_product": cat_shape_product,
        "cat_shape_free_pack": cat_shape_free_pack,
        "products": Product.objects.filter(is_active=True),
        "articles": Article.objects.filter(published=True)[:3],
        "reviews": Review.objects.filter(is_published=True),
        "homepage_visuals": HomepageVisuals.objects.first(),
    })


def subscribe(request, pack_id):
    pack = get_object_or_404(FreePack, id=pack_id, is_active=True)
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        consent = request.POST.get("consent") == "on"
        if email and consent:
            Subscriber.objects.get_or_create(email=email, defaults={"consent": True, "pack": pack})
            PdfDownload.objects.create(pack=pack, email=email)
            send_mail(
                f"Новый лид (бесплатный PDF): {pack.title} — Puzzle Garden",
                f"Пользователь скачал бесплатный PDF.\nEmail: {email}\nКнига: {pack.title}",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            if pack.pdf_data:
                filename = pack.pdf_filename or f"{pack.title}.pdf"
                return FileResponse(io.BytesIO(bytes(pack.pdf_data)), as_attachment=True, filename=filename)
            if pack.pdf:
                return FileResponse(pack.pdf.open("rb"), as_attachment=True, filename=f"{pack.title}.pdf")
    return render(request, "store/subscribe.html", {"pack": pack, "error": request.method == "POST"})


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, published=True)
    return render(request, "store/article.html", {"article": article})


def privacy_policy(request):
    return render(request, "store/privacy.html")


def terms_of_use(request):
    return render(request, "store/terms.html")


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("account")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})


def account(request):
    purchases = (
        Purchase.objects.filter(user=request.user).select_related("product")
        if request.user.is_authenticated else Purchase.objects.none()
    )
    cart = get_cart(request)
    cart_items = []
    cart_total = Decimal('0')
    totals_by_currency = {}

    for product_id, quantity in cart.items():
        product = Product.objects.filter(id=int(product_id), is_active=True).first()
        if not product:
            continue
        quantity = max(1, int(quantity))
        line_total = product.price * quantity
        cart_total += line_total
        cart_items.append({"product": product, "quantity": quantity, "line_total": line_total})
        totals_by_currency[product.currency] = totals_by_currency.get(product.currency, Decimal('0')) + line_total

    return render(request, "store/account.html", {
        "purchases": purchases,
        "cart_items": cart_items,
        "cart_total": cart_total,
        "cart_totals": [{"total": amount, "symbol": "$" if currency == "USD" else "\u20ac"} for currency, amount in totals_by_currency.items()],
        "last_order": request.session.pop('last_order', None),
        "last_order_contact": request.session.pop('last_order_contact', None),
    })


@login_required
def download_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if not Purchase.objects.filter(user=request.user, product=product).exists():
        raise Http404
    if not product.pdf:
        raise Http404
    return FileResponse(product.pdf.open("rb"), as_attachment=True, filename=f"{product.title}.pdf")


def get_cart(request):
    return request.session.setdefault('cart', {})


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = get_cart(request)
    current_ids = [int(item_id) for item_id in cart if item_id.isdigit()]
    current_currencies = set(Product.objects.filter(id__in=current_ids, is_active=True).values_list('currency', flat=True))
    if current_currencies and product.currency not in current_currencies:
        messages.error(request, "Your cart can contain products priced in one currency at a time.")
        return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')
    key = str(product.id)
    cart[key] = int(cart.get(key, 0)) + 1
    request.session.modified = True
    return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')


def cart_remove(request, product_id):
    cart = get_cart(request)
    cart.pop(str(product_id), None)
    request.session.modified = True
    return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')


def cart_quantity(request, product_id):
    if request.method == 'POST':
        quantity = max(1, min(99, int(request.POST.get('quantity', 1))))
        cart = get_cart(request)
        cart[str(product_id)] = quantity
        request.session.modified = True
    return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')


def checkout(request):
    cart = get_cart(request)
    if not cart:
        return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')

    if request.method == 'POST':
        customer_email = request.POST.get('email', '').strip()
        contact_method = request.POST.get('contact_method', '').strip().lower()
        whatsapp_input = request.POST.get('whatsapp', '').strip()
        items = []
        total = Decimal('0')

        if contact_method not in {'email', 'whatsapp'}:
            messages.error(request, "Выберите способ связи: электронная почта или WhatsApp.")
            return redirect('account')

        for product_id, quantity in cart.items():
            product = get_object_or_404(Product, id=int(product_id), is_active=True)
            quantity = max(1, int(quantity))
            line_total = product.price * quantity
            total += line_total
            items.append((product, quantity, line_total))

        currencies = {product.currency for product, _, _ in items}
        if len(currencies) > 1:
            messages.error(request, "Your cart can contain products priced in one currency at a time.")
            return redirect('account')
        currency = items[0][0].currency
        currency_symbol = items[0][0].currency_symbol

        if request.user.is_authenticated:
            if customer_email:
                request.user.email = customer_email
                request.user.save(update_fields=['email'])
            customer_email = customer_email or request.user.email

        whatsapp_number = ''
        if contact_method == 'email':
            if not customer_email:
                messages.error(request, "Укажите адрес электронной почты для связи.")
                return redirect('account')
            try:
                validate_email(customer_email)
            except ValidationError:
                messages.error(request, "Проверьте адрес электронной почты.")
                return redirect('account')
        else:
            digits = re.sub(r'\D', '', whatsapp_input)
            if not 8 <= len(digits) <= 15:
                messages.error(request, "Укажите корректный номер WhatsApp с кодом страны.")
                return redirect('account')
            whatsapp_number = ('+' if whatsapp_input.startswith('+') else '') + digits

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            email=customer_email,
            contact_method=contact_method,
            whatsapp=whatsapp_number,
            total=total,
            currency=currency,
        )

        contact_details = f"Email: {customer_email}" if contact_method == 'email' else f"WhatsApp: {whatsapp_number}"
        order_lines = [f"Contact method: {contact_method}", f"Customer contact: {contact_details}"]
        for product, quantity, line_total in items:
            OrderItem.objects.create(order=order, product=product, quantity=quantity, price=product.price)
            order_lines.append(f"{product.title} | {quantity} pcs | {line_total:.2f} {product.currency_symbol}")

        order_message = (
            f"Новый заказ №{order.id}\n"
            f"Email клиента: {customer_email or 'не указан'}\n"
            f"Total: {total:.2f} {currency_symbol}\n\n"
            + "\n".join(order_lines)
        )

        send_mail(
            f"Новый заказ №{order.id} — Puzzle Garden",
            order_message,
            settings.DEFAULT_FROM_EMAIL,
            [settings.STORE_EMAIL],
            fail_silently=True,
        )

        if customer_email and contact_method == 'email':
            send_mail(
                f"Puzzle Garden — ваш заказ №{order.id}",
                f"Спасибо за ваш заказ №{order.id}.\nВскоре наш оператор свяжется с вами.",
                settings.DEFAULT_FROM_EMAIL,
                [customer_email],
                fail_silently=True,
            )

        request.session['cart'] = {}
        request.session['last_order'] = order.id
        request.session['last_order_contact'] = contact_method
        request.session.modified = True
        return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')

    return redirect('account')


def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')



def submit_review(request):
    if request.method == 'POST':
        author_name = request.POST.get('author_name', '').strip()
        text = request.POST.get('text', '').strip()
        try:
            rating = max(1, min(5, int(request.POST.get('rating', 5))))
        except (TypeError, ValueError):
            rating = 5
        if author_name and text:
            Review.objects.create(
                author_name=author_name[:80],
                rating=rating,
                text=text,
                is_published=False,
            )
            send_mail(
                f"Новый отзыв на модерацию от {author_name[:80]} — Puzzle Garden",
                f"Имя: {author_name}\nОценка: {rating}/5\nОтзыв:\n{text}\n\nОдобрить отзыв можно в админке (/admin/store/review/).",
                settings.DEFAULT_FROM_EMAIL,
                [settings.STORE_EMAIL],
                fail_silently=True,
            )
            messages.success(request, "Спасибо! Ваш отзыв отправлен на модерацию. / Thank you! Your review has been submitted for moderation.")
    return redirect('/#reviews')
