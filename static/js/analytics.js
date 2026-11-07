/**
 * Sinha Motors - SEO & Conversion Event Tracking
 * Tracks WhatsApp, Call, Lead Submissions, Filters, and Gallery actions.
 */
(function() {
  'use strict';

  function trackEvent(eventName, params) {
    params = params || {};

    // Google Analytics 4 (gtag)
    if (typeof window.gtag === 'function') {
      window.gtag('event', eventName, params);
    }

    // Google Tag Manager (dataLayer)
    if (Array.isArray(window.dataLayer)) {
      window.dataLayer.push(Object.assign({ event: eventName }, params));
    }

    // Meta Pixel (fbq)
    if (typeof window.fbq === 'function') {
      window.fbq('trackCustom', eventName, params);
    }
  }

  // Expose globally
  window.sinhaTrackEvent = trackEvent;

  document.addEventListener('DOMContentLoaded', function() {
    // 1. WhatsApp Clicks
    document.addEventListener('click', function(e) {
      var target = e.target.closest('a[href*="wa.me"], a[href*="whatsapp.com"]');
      if (target) {
        var carName = target.getAttribute('data-car-name') || target.closest('[data-car-title]')?.getAttribute('data-car-title') || '';
        trackEvent('whatsapp_click', {
          car_name: carName,
          target_url: target.href,
          page_location: window.location.href
        });
      }
    });

    // 2. Call Clicks
    document.addEventListener('click', function(e) {
      var target = e.target.closest('a[href^="tel:"]');
      if (target) {
        trackEvent('call_click', {
          phone_number: target.href.replace('tel:', ''),
          page_location: window.location.href
        });
      }
    });

    // 3. Lead Form Submissions
    document.addEventListener('submit', function(e) {
      var form = e.target;
      if (form && (form.id === 'contact-form' || form.id === 'inquiry-form' || form.id === 'sell-car-form' || form.hasAttribute('data-lead-form'))) {
        var formType = form.getAttribute('data-lead-type') || form.id || 'lead_form';
        trackEvent('lead_submit', {
          form_type: formType,
          page_location: window.location.href
        });
      }
    });

    // 4. Inventory Filter Usage
    var inventoryFilterForm = document.getElementById('inventory-filter-form');
    if (inventoryFilterForm) {
      inventoryFilterForm.addEventListener('change', function(e) {
        trackEvent('filter_use', {
          filter_field: e.target.name,
          filter_value: e.target.value
        });
      });
    }

    // 5. Gallery Lightbox Open Event
    window.addEventListener('gallery-open', function(e) {
      trackEvent('gallery_open', {
        car_name: e.detail?.carName || '',
        image_index: e.detail?.index || 0
      });
    });
  });
})();

