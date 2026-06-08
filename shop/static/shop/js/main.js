/* ── Тема ──────────────────────────────────────────────── */
function applyTheme(theme) {
    const btn = document.getElementById('theme-toggle');
    if (theme === 'light') {
        document.body.classList.add('light');
        if (btn) btn.innerHTML = '☀️ Светлая';
    } else {
        document.body.classList.remove('light');
        if (btn) btn.innerHTML = '🌙 Тёмная';
    }
}

function toggleTheme() {
    const isLight = document.body.classList.contains('light');
    const next = isLight ? 'dark' : 'light';
    localStorage.setItem('akbar-theme', next);
    applyTheme(next);
}

// Применить тему сразу при загрузке (до DOMContentLoaded, без мигания)
(function () {
    const saved = localStorage.getItem('akbar-theme') || 'dark';
    applyTheme(saved);
})();

$(document).ready(function () {

    function getCsrf() {
        const match = document.cookie.match(/csrftoken=([^;]+)/);
        return match ? match[1] : '';
    }

    function updateNavCart(totalItems, totalPrice) {
        $('#cart-total-items').text(totalItems);
        $('#cart-total-price').text(totalPrice.toFixed(0) + ' сом');
    }

    function showToast(msg, type) {
        const toast = $('#cart-toast');
        toast.removeClass('text-bg-success text-bg-danger').addClass(type === 'error' ? 'text-bg-danger' : 'text-bg-success');
        $('#toast-message').text(msg);
        new bootstrap.Toast(toast[0], { delay: 2500 }).show();
    }

    /* ── Добавить в корзину ── */
    $(document).on('click', '.add-to-cart', function () {
        const btn = $(this);
        const productId = btn.data('id');
        const quantity = parseInt($('#quantity').val()) || 1;

        $.ajax({
            url: '/cart/add/',
            type: 'POST',
            headers: { 'X-CSRFToken': getCsrf() },
            data: { product_id: productId, quantity: quantity },
            success: function (data) {
                if (data.status === 'success') {
                    updateNavCart(data.total_items, data.total_price);
                    showToast('«' + data.product_name + '» добавлен в корзину');
                    const orig = btn.html();
                    btn.html('<i class="fas fa-check"></i> Добавлено!').prop('disabled', true);
                    setTimeout(() => btn.html(orig).prop('disabled', false), 1200);
                }
            },
            error: function () { showToast('Ошибка при добавлении', 'error'); }
        });
    });

    /* ── Удалить из корзины ── */
    $(document).on('click', '.remove-from-cart', function () {
        const productId = $(this).data('id');
        $.ajax({
            url: '/cart/remove/',
            type: 'POST',
            headers: { 'X-CSRFToken': getCsrf() },
            data: { product_id: productId },
            success: function (data) {
                if (data.status === 'success') {
                    $(`tr[data-product-id="${productId}"]`).fadeOut(300, function () {
                        $(this).remove();
                        if (data.total_items === 0) location.reload();
                    });
                    updateNavCart(data.total_items, data.total_price);
                    $('#cart-total').text(data.total_price.toFixed(2) + ' сом');
                    $('#cart-items-count').text(data.total_items);
                }
            }
        });
    });

    /* ── Обновить количество в корзине (прямой ввод) ── */
    $(document).on('change', '.cart-quantity', function () {
        const productId = $(this).data('id');
        const quantity = parseInt($(this).val()) || 1;
        updateCartItem(productId, quantity);
    });

    /* ── Кнопки +/− в корзине ── */
    $(document).on('click', '.cart-increment', function () {
        const id = $(this).data('id');
        const input = $(`.cart-quantity[data-id="${id}"]`);
        const max = parseInt(input.attr('max')) || 9999;
        const val = Math.min(parseInt(input.val()) + 1, max);
        input.val(val);
        updateCartItem(id, val);
    });

    $(document).on('click', '.cart-decrement', function () {
        const id = $(this).data('id');
        const input = $(`.cart-quantity[data-id="${id}"]`);
        const val = Math.max(parseInt(input.val()) - 1, 1);
        input.val(val);
        updateCartItem(id, val);
    });

    function updateCartItem(productId, quantity) {
        $.ajax({
            url: '/cart/update/',
            type: 'POST',
            headers: { 'X-CSRFToken': getCsrf() },
            data: { product_id: productId, quantity: quantity },
            success: function (data) {
                if (data.status === 'success') {
                    updateNavCart(data.total_items, data.total_price);
                    $(`tr[data-product-id="${productId}"] .item-subtotal`).text(data.item_subtotal.toFixed(2) + ' сом');
                    $('#cart-total').text(data.total_price.toFixed(2) + ' сом');
                    $('#cart-items-count').text(data.total_items);
                }
            }
        });
    }

    /* ── Избранное ── */
    $(document).on('click', '.favorite-btn', function () {
        const btn = $(this);
        const productId = btn.data('id');

        $.ajax({
            url: '/favorite/toggle/',
            type: 'POST',
            headers: { 'X-CSRFToken': getCsrf() },
            data: { product_id: productId },
            success: function (data) {
                if (data.status === 'success') {
                    if (data.is_favorite) {
                        btn.find('i').removeClass('fa-regular').addClass('fa-solid');
                        btn.find('.fav-text').text('В избранном');
                        showToast('Добавлено в избранное');
                    } else {
                        btn.find('i').removeClass('fa-solid').addClass('fa-regular');
                        btn.find('.fav-text').text('В избранное');
                        // удаляем карточку со страницы избранного
                        const card = btn.closest('[id^="fav-"]');
                        if (card.length) card.fadeOut(300, () => card.remove());
                        showToast('Удалено из избранного');
                    }
                }
            },
            error: function () { showToast('Войдите, чтобы добавить в избранное', 'error'); }
        });
    });

    /* ── Сортировка каталога ── */
    $('#sort-select').on('change', function () {
        const url = new URL(window.location.href);
        url.searchParams.set('sort', $(this).val());
        url.searchParams.delete('page');
        window.location.href = url.toString();
    });

    /* ── Кнопки +/− на странице товара ── */
    $('.increment').on('click', function () {
        const input = $('#quantity');
        const max = parseInt(input.attr('max')) || 9999;
        const val = Math.min(parseInt(input.val()) + 1, max);
        input.val(val);
    });

    $('.decrement').on('click', function () {
        const input = $('#quantity');
        const val = Math.max(parseInt(input.val()) - 1, 1);
        input.val(val);
    });

});
