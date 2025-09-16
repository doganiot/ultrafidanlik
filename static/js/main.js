// Ultra Fidanlık Yönetim Sistemi - Ana JavaScript Dosyası

document.addEventListener('DOMContentLoaded', function() {
    // Sayfa yüklendiğinde çalışacak fonksiyonlar
    initParselTooltips();
    initSearchFilters();
    initFormValidations();
    initResponsiveFeatures();

    console.log('Ultra Fidanlık Yönetim Sistemi yüklendi!');
});

// Parsel tooltip'leri
function initParselTooltips() {
    const parselKutular = document.querySelectorAll('.parsel-kutu');

    parselKutular.forEach(kutu => {
        const link = kutu.querySelector('.parsel-link');
        const tooltip = document.createElement('div');
        tooltip.className = 'parsel-tooltip';
        tooltip.textContent = `${link.querySelector('.parsel-durum').textContent} - ${link.querySelector('.parsel-alan').textContent}`;
        document.body.appendChild(tooltip);

        kutu.addEventListener('mouseenter', function(e) {
            const rect = kutu.getBoundingClientRect();
            tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
            tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
            tooltip.classList.add('show');
        });

        kutu.addEventListener('mouseleave', function() {
            tooltip.classList.remove('show');
        });
    });
}

// Arama ve filtreleme
function initSearchFilters() {
    // Stok filtresi
    const fidanTuruSelect = document.getElementById('fidan-turu-filter');
    if (fidanTuruSelect) {
        fidanTuruSelect.addEventListener('change', function() {
            const selectedValue = this.value;
            const currentUrl = new URL(window.location);

            if (selectedValue) {
                currentUrl.searchParams.set('fidan_turu', selectedValue);
            } else {
                currentUrl.searchParams.delete('fidan_turu');
            }

            window.location.href = currentUrl.toString();
        });
    }

    // İşçi filtresi
    const isciSelect = document.getElementById('isci-filter');
    if (isciSelect) {
        isciSelect.addEventListener('change', function() {
            const selectedValue = this.value;
            const currentUrl = new URL(window.location);

            if (selectedValue) {
                currentUrl.searchParams.set('isci', selectedValue);
            } else {
                currentUrl.searchParams.delete('isci');
            }

            window.location.href = currentUrl.toString();
        });
    }

    // İş durumu filtresi
    const durumSelect = document.getElementById('durum-filter');
    if (durumSelect) {
        durumSelect.addEventListener('change', function() {
            const selectedValue = this.value;
            const currentUrl = new URL(window.location);

            if (selectedValue) {
                currentUrl.searchParams.set('durum', selectedValue);
            } else {
                currentUrl.searchParams.delete('durum');
            }

            window.location.href = currentUrl.toString();
        });
    }
}

// Form validasyonları
function initFormValidations() {
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.classList.add('is-invalid');
                    isValid = false;
                } else {
                    field.classList.remove('is-invalid');
                }
            });

            if (!isValid) {
                e.preventDefault();
                showAlert('Lütfen tüm zorunlu alanları doldurun!', 'danger');
            }
        });
    });

    // Sayısal input kontrolü
    const numberInputs = document.querySelectorAll('input[type="number"]');
    numberInputs.forEach(input => {
        input.addEventListener('input', function() {
            const value = parseFloat(this.value);
            const min = parseFloat(this.min) || 0;
            const max = parseFloat(this.max);

            if (value < min) {
                this.value = min;
            } else if (max && value > max) {
                this.value = max;
            }
        });
    });
}

// Responsive özellikler
function initResponsiveFeatures() {
    // Mobil menü kontrolü
    const navbarToggler = document.querySelector('.navbar-toggler');
    if (navbarToggler) {
        navbarToggler.addEventListener('click', function() {
            const navbarCollapse = document.querySelector('.navbar-collapse');
            navbarCollapse.classList.toggle('show');
        });
    }

    // Parsel haritası responsive
    window.addEventListener('resize', function() {
        updateParselLayout();
    });

    updateParselLayout();
}

function updateParselLayout() {
    const parselHaritasi = document.querySelector('.parsel-haritasi');
    if (!parselHaritasi) return;

    const width = window.innerWidth;
    let columns;

    if (width < 576) {
        columns = 4; // Çok küçük ekranlar
    } else if (width < 768) {
        columns = 6; // Mobil
    } else if (width < 992) {
        columns = 8; // Tablet
    } else {
        columns = 10; // Desktop
    }

    parselHaritasi.style.gridTemplateColumns = `repeat(${columns}, 1fr)`;
}

// Alert gösterme fonksiyonu
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alertDiv);

    // 5 saniye sonra otomatik kapat
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Loading gösterici
function showLoading(element) {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'text-center py-4';
    loadingDiv.innerHTML = `
        <div class="spinner mx-auto"></div>
        <p class="mt-2 text-muted">Yükleniyor...</p>
    `;

    if (typeof element === 'string') {
        document.querySelector(element).innerHTML = loadingDiv.outerHTML;
    } else {
        element.innerHTML = loadingDiv.outerHTML;
    }
}

// AJAX işlemleri için yardımcı fonksiyon
function ajaxRequest(url, method = 'GET', data = null) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();

        xhr.open(method, url, true);
        xhr.setRequestHeader('Content-Type', 'application/json');
        xhr.setRequestHeader('X-CSRFToken', getCsrfToken());

        xhr.onload = function() {
            if (xhr.status >= 200 && xhr.status < 300) {
                try {
                    const response = JSON.parse(xhr.responseText);
                    resolve(response);
                } catch (e) {
                    resolve(xhr.responseText);
                }
            } else {
                reject(new Error(`HTTP ${xhr.status}: ${xhr.statusText}`));
            }
        };

        xhr.onerror = function() {
            reject(new Error('Ağ hatası'));
        };

        if (data) {
            xhr.send(JSON.stringify(data));
        } else {
            xhr.send();
        }
    });
}

// CSRF token alma
function getCsrfToken() {
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
    return csrfToken ? csrfToken.value : '';
}

// Sayfa içi linkler için smooth scroll
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Klavye kısayolları
document.addEventListener('keydown', function(e) {
    // Ctrl + / ile arama odağı
    if (e.ctrlKey && e.key === '/') {
        e.preventDefault();
        const searchInput = document.querySelector('input[type="search"], input[name*="search"]');
        if (searchInput) {
            searchInput.focus();
        }
    }

    // Escape ile modal kapatma
    if (e.key === 'Escape') {
        const modals = document.querySelectorAll('.modal.show');
        modals.forEach(modal => {
            const bsModal = bootstrap.Modal.getInstance(modal);
            if (bsModal) {
                bsModal.hide();
            }
        });
    }
});

// Otomatik sayfa yenileme (her 5 dakikada bir)
let autoRefreshInterval;
function startAutoRefresh() {
    autoRefreshInterval = setInterval(() => {
        // Sadece ana sayfada çalışsın
        if (window.location.pathname === '/' || window.location.pathname.endsWith('/ana_sayfa/')) {
            // Sessiz güncelleme - sadece hava durumu ve aktif işler
            updateDynamicContent();
        }
    }, 5 * 60 * 1000); // 5 dakika
}

function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
    }
}

// Dinamik içerik güncelleme
function updateDynamicContent() {
    // Hava durumu kartını güncelle
    const havaDurumuCard = document.querySelector('.card:has(.fa-cloud-sun)');
    if (havaDurumuCard) {
        fetch(window.location.href)
            .then(response => response.text())
            .then(html => {
                const parser = new DOMParser();
                const newDoc = parser.parseFromString(html, 'text/html');
                const newHavaDurumu = newDoc.querySelector('.card:has(.fa-cloud-sun)');

                if (newHavaDurumu) {
                    havaDurumuCard.innerHTML = newHavaDurumu.innerHTML;
                }
            })
            .catch(error => console.log('Güncelleme hatası:', error));
    }
}

// Sayfa görünürlüğü değiştiğinde
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        stopAutoRefresh();
    } else {
        startAutoRefresh();
    }
});

// Sayfa yüklendiğinde otomatik yenilemeyi başlat
startAutoRefresh();

// Export fonksiyonları (modüler kullanım için)
window.UltraFidanlik = {
    showAlert,
    showLoading,
    ajaxRequest,
    startAutoRefresh,
    stopAutoRefresh
};
