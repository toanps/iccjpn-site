/**
 * ICC JAPAN - Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {

    // Show success message if redirected after form submission
    if (window.location.search.includes('success=true')) {
        var successDiv = document.getElementById('formSuccess');
        var form = document.getElementById('contactForm');
        if (successDiv) successDiv.style.display = 'block';
        if (form) form.style.display = 'none';
        // Scroll to contact section
        var contactSection = document.getElementById('contact');
        if (contactSection) {
            setTimeout(function() {
                contactSection.scrollIntoView({ behavior: 'smooth' });
            }, 300);
        }
    }
    
    // ==========================================================================
    // Mobile Navigation
    // ==========================================================================
    
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const nav = document.getElementById('nav');
    
    if (mobileMenuBtn && nav) {
        function setMenuOpen(open) {
            mobileMenuBtn.classList.toggle('active', open);
            nav.classList.toggle('active', open);
            mobileMenuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
        }

        mobileMenuBtn.addEventListener('click', function() {
            setMenuOpen(!nav.classList.contains('active'));
        });

        // Close menu when clicking nav links
        const navLinks = nav.querySelectorAll('a');
        navLinks.forEach(function(link) {
            link.addEventListener('click', function() {
                setMenuOpen(false);
            });
        });

        // Escape closes the menu and returns focus to the trigger.
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && nav.classList.contains('active')) {
                setMenuOpen(false);
                mobileMenuBtn.focus();
            }
        });
    }
    
    // ==========================================================================
    // Header Scroll Effect
    // ==========================================================================
    
    const header = document.getElementById('header');
    let lastScrollY = window.scrollY;
    
    function handleScroll() {
        const currentScrollY = window.scrollY;
        
        // Toggle the translucent header treatment on scroll
        header.classList.toggle('is-scrolled', currentScrollY > 24);
        
        lastScrollY = currentScrollY;
    }
    
    window.addEventListener('scroll', handleScroll, { passive: true });
    
    // ==========================================================================
    // Back to Top Button
    // ==========================================================================
    
    const backToTopBtn = document.getElementById('backToTop');
    
    function toggleBackToTop() {
        if (window.scrollY > 500) {
            backToTopBtn.classList.add('visible');
        } else {
            backToTopBtn.classList.remove('visible');
        }
    }
    
    if (backToTopBtn) {
        window.addEventListener('scroll', toggleBackToTop, { passive: true });
        backToTopBtn.addEventListener('click', function(e) {
            e.preventDefault();
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
    }
    
    // ==========================================================================
    // Smooth Scroll for Anchor Links
    // ==========================================================================
    
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href');
            
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                e.preventDefault();
                
                const headerHeight = header.offsetHeight;
                const targetPosition = targetElement.getBoundingClientRect().top + window.scrollY - headerHeight;
                
                window.scrollTo({
                    top: targetPosition,
                    behavior: 'smooth'
                });
            }
        });
    });
    
    // ==========================================================================
    // Form Validation & Submission
    // ==========================================================================
    
    const contactForm = document.getElementById('contactForm');
    
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            // Basic validation
            const requiredFields = contactForm.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(function(field) {
                if (!field.value.trim()) {
                    isValid = false;
                    field.style.borderColor = '#DA251D';
                } else {
                    field.style.borderColor = '#E0E0E0';
                }
            });
            
            // Email validation
            const emailField = contactForm.querySelector('#email');
            if (emailField && emailField.value) {
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (!emailRegex.test(emailField.value)) {
                    isValid = false;
                    emailField.style.borderColor = '#DA251D';
                }
            }
            
            if (!isValid) {
                e.preventDefault();
                alert('必須項目をすべてご入力ください。');
                return false;
            }
            
            // Netlify Forms handles submission natively
            // Form will POST and redirect via Netlify
        });
        
        // Clear error styling on input
        contactForm.querySelectorAll('input, textarea, select').forEach(function(field) {
            field.addEventListener('input', function() {
                this.style.borderColor = '#E0E0E0';
            });
        });
    }
    
    // ==========================================================================
    // Scroll reveal
    // ==========================================================================
    // The reveal itself is pure CSS (see .reveal in app.css) so content is
    // visible without JS. This only opts elements in, and bails out entirely
    // for users who ask for reduced motion.

    const reduceMotion = window.matchMedia(
        '(prefers-reduced-motion: reduce)'
    ).matches;

    if (!reduceMotion && 'IntersectionObserver' in window) {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, observerOptions);

        document.querySelectorAll(
            '.feature-card, .service-card, .stat-card, .why-us-item, '
            + '.process-step, .merged-path, .merged-field, .merged-step'
        ).forEach(function(el) {
            el.classList.add('reveal');
            observer.observe(el);
        });
    }
    
    // ==========================================================================
    // Stats Counter Animation
    // ==========================================================================
    
    function animateCounter(element, target, suffix = '') {
        const duration = 2000;
        const start = 0;
        const increment = target / (duration / 16);
        let current = start;
        
        const timer = setInterval(function() {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            element.textContent = Math.floor(current) + suffix;
        }, 16);
    }
    
    // Observe stats for animation
    const statsObserver = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                const statCards = entry.target.querySelectorAll('.stat-number-lg');
                statCards.forEach(function(stat) {
                    const text = stat.textContent;
                    const number = parseInt(text);
                    const suffix = text.replace(/[0-9]/g, '');
                    
                    if (!isNaN(number) && !stat.dataset.animated) {
                        stat.dataset.animated = 'true';
                        animateCounter(stat, number, suffix);
                    }
                });
                statsObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    const statsSection = document.querySelector('.stats-showcase');
    if (statsSection) {
        statsObserver.observe(statsSection);
    }
    
    // ==========================================================================
    // Console Easter Egg
    // ==========================================================================
    
    console.log('%c🌏 ICC JAPAN 🇯🇵', 'font-size: 24px; font-weight: bold; color: #DA251D;');
    console.log('%c外国人人材と日本企業をつなぐ架け橋', 'font-size: 14px; color: #424242;');
    console.log('%c採用のご相談は thucao@iccjpn.com まで', 'font-size: 12px; color: #757575;');
    
});
