/* The filter dropdowns of the list pages (products, requirements, data, data
   providers). A filter is a <select> whose id is the querystring parameter.
   The selected values are kept in the URL and in the table's saved state,
   sent with every request, and the options are replaced by the ones of the
   response (the values of the filtered records). */
var ListFilters = (function () {
  function fromUrl() {
    var values = {};
    window.location.search.substring(1).split('&').forEach(function (param) {
      if (!param) {
        return;
      }
      var parts = param.split('=');
      values[parts[0]] = decodeURIComponent(parts[1]);
    });
    return values;
  }

  function isSet(value) {
    return value && value !== 'All';
  }

  function Filters(keys) {
    this.keys = keys;
    this.initial = fromUrl();
    const initial = this.initial;
    Object.keys(initial).forEach(function (key) {
      $('#' + key).val(initial[key]);
    });
  }

  // '#a,#b,...': all the dropdowns, for jQuery
  Filters.prototype.selector = function () {
    return this.keys.map(function (key) { return '#' + key; }).join(',');
  };

  // Adds the selected values to `data` (a request, a saved state).
  Filters.prototype.addTo = function (data) {
    this.keys.forEach(function (key) {
      data[key] = $('#' + key).val();
    });
    return data;
  };

  // DataTables stateSaveParams: saves the values, and shows them in the URL.
  Filters.prototype.save = function (data) {
    this.addTo(data);
    var params = this.keys.filter(function (key) {
      return isSet(data[key]);
    }).map(function (key) {
      return key + '=' + encodeURIComponent(data[key]);
    });
    if (params.length) {
      window.history.pushState({}, '', '?' + params.join('&'));
    } else {
      window.history.pushState({}, '', window.location.pathname);
    }
  };

  // DataTables stateLoadParams: the URL wins over the saved state.
  Filters.prototype.load = function (data) {
    Object.assign(data, this.initial);
    this.keys.forEach(function (key) {
      $('#' + key).val(data[key]);
    });
  };

  // Replaces the options of the dropdowns with the ones of the response.
  Filters.prototype.updateOptions = function (options) {
    $.each(options || {}, function (key, optionData) {
      var select = $('#' + key);
      select.find('option').remove();
      select.append($('<option>', {value: 'All', text: 'All'}));
      $.each(optionData.options, function (_i, option) {
        var label = option;
        if (typeof option === 'boolean') {
          label = option ? 'Yes' : 'No';
        }
        // built as DOM nodes: the options are user-entered names, never parsed as HTML
        select.append($('<option>', {
          value: option,
          text: label,
          selected: String(option) === String(optionData.selected)
        }));
      });
    });
  };

  // Sets every dropdown back to 'All'.
  Filters.prototype.reset = function () {
    $(this.selector()).val('All');
  };

  return {
    create: function (keys) {
      return new Filters(keys);
    }
  };
})();
