// Host Page JavaScript Functionality

$(document).ready(function() {
    // Table capacity data from Django (will be passed from template)
    let tableCapacities = {};

    // Table status styling configuration
    const tableStatusConfig = {
        'Ready': {
            bgColor: '#d4edda',
            borderColor: '#28a745',
            statusBg: '#28a745',
            statusColor: 'white',
            gradient: 'linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%)'
        },
        'Seated': {
            bgColor: '#fff3cd',
            borderColor: '#ffc107',
            statusBg: '#ffc107',
            statusColor: '#212529',
            gradient: 'linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%)'
        },
        'Closed': {
            bgColor: '#f8d7da',
            borderColor: '#dc3545',
            statusBg: '#dc3545',
            statusColor: 'white',
            gradient: 'linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%)'
        }
    };

    // Function to beautify table boxes with jQuery UI
    function beautifyTableBoxes() {
        $('.table').each(function() {
            const $table = $(this);
            const status = $table.find('.table-status').text().trim();
            const config = tableStatusConfig[status] || tableStatusConfig['Ready'];
            
            // Apply jQuery UI styling
            $table.css({
                'background': config.gradient,
                'border': `3px solid ${config.borderColor}`,
                'border-radius': '15px',
                'height': '120px',
                'box-shadow': '0 4px 8px rgba(0,0,0,0.1)',
                'transition': 'all 0.3s ease'
            });

            // Style table number
            $table.find('.table-number').css({
                'font-size': '18px',
                'font-weight': '700',
                'margin-bottom': '5px',
                'color': '#2c3e50'
            });

            // Style status badge
            $table.find('.table-status').css({
                'font-size': '12px',
                'padding': '4px 8px',
                'border-radius': '12px',
                'margin-bottom': '5px',
                'font-weight': '600',
                'text-transform': 'uppercase',
                'letter-spacing': '0.5px',
                'background-color': config.statusBg,
                'color': config.statusColor
            });

            // Style seats info
            $table.find('.table-seats').css({
                'font-size': '11px',
                'color': '#666',
                'background-color': 'rgba(255,255,255,0.8)',
                'padding': '2px 6px',
                'border-radius': '8px',
                'margin-top': '2px'
            });

            // Add jQuery UI hover effects
            $table.hover(
                function() {
                    $(this).css({
                        'transform': 'translateY(-2px)',
                        'box-shadow': '0 6px 12px rgba(0,0,0,0.15)'
                    });
                },
                function() {
                    $(this).css({
                        'transform': 'translateY(0)',
                        'box-shadow': '0 4px 8px rgba(0,0,0,0.1)'
                    });
                }
            );

            // Add click animation
            $table.off('click.tableClick').on('click.tableClick', function() {
                $(this).effect('bounce', { times: 2, distance: 10 }, 300);
            });

            // Add jQuery UI tooltip
            $table.attr('title', `Table ${$table.find('.table-number').text().replace('Table ', '')} - ${status} - ${$table.find('.table-seats').text()}`);
        });
    }

    // Function to add pulsing animation for ready tables
    function addPulseAnimation() {
        $('.table').each(function() {
            const $table = $(this);
            const status = $table.find('.table-status').text().trim();
            
            if (status === 'Ready') {
                // Add pulsing effect for ready tables
                $table.css('animation', 'pulse 2s infinite');
            }
        });
    }

    // Function to initialize table beautification
    function initializeTables() {
        beautifyTableBoxes();
        addPulseAnimation();
    }

    // Real-time validation with jQuery
    function initializeFormValidation() {
        const $tableSelect = $('#id_customer_table_no');
        const $peopleInput = $('#id_number_of_people');
        const $capacityInfo = $('#table-capacity-info');
        const $submitBtn = $('.add-customer-btn');

        function validateCapacity() {
            const selectedTableId = $tableSelect.val();
            const numberOfPeople = parseInt($peopleInput.val()) || 0;
            
            if (selectedTableId && numberOfPeople > 0) {
                const tableCapacity = tableCapacities[selectedTableId];
                
                if (numberOfPeople > tableCapacity) {
                    $capacityInfo.removeClass('text-success text-muted').addClass('text-danger')
                        .text(`⚠️ Table ${selectedTableId} can only seat ${tableCapacity} people (you selected ${numberOfPeople})`);
                    $submitBtn.prop('disabled', true).text('Party too large for selected table');
                } else {
                    $capacityInfo.removeClass('text-danger text-muted').addClass('text-success')
                        .text(`✅ Table ${selectedTableId} can accommodate ${numberOfPeople} people (capacity: ${tableCapacity})`);
                    $submitBtn.prop('disabled', false).text('Seat Customer');
                }
            } else if (selectedTableId) {
                const tableCapacity = tableCapacities[selectedTableId];
                $capacityInfo.removeClass('text-success text-danger').addClass('text-muted')
                    .text(`Table ${selectedTableId} capacity: ${tableCapacity} people`);
                $submitBtn.prop('disabled', false).text('Seat Customer');
            } else {
                $capacityInfo.removeClass('text-success text-danger').addClass('text-muted')
                    .text('Select a table to see capacity');
                $submitBtn.prop('disabled', false).text('Seat Customer');
            }
        }

        // Event handlers with jQuery
        $tableSelect.on('change', validateCapacity);
        $peopleInput.on('input', validateCapacity);
        
        // Initial validation
        validateCapacity();
    }

    // Function to enhance form elements
    function enhanceFormElements() {
        // Add jQuery UI effects to form elements
        $('.form-group input, .form-group select').focus(function() {
            $(this).css({
                'border-color': '#28a745',
                'box-shadow': '0 0 0 3px rgba(40, 167, 69, 0.1)'
            });
        }).blur(function() {
            $(this).css({
                'border-color': '#e9ecef',
                'box-shadow': 'none'
            });
        });

        // Add jQuery UI button styling
        $('.add-customer-btn').button({
            icons: {
                primary: 'ui-icon-person'
            }
        });
    }

    // Function to add table dialog functionality
    function initializeTableDialogs() {
        $('.table').off('click.tableDialog').on('click.tableDialog', function() {
            const tableNumber = $(this).find('.table-number').text();
            const status = $(this).find('.table-status').text();
            const seats = $(this).find('.table-seats').text();
            
            $('<div>')
                .html(`
                    <h3>${tableNumber}</h3>
                    <p><strong>Status:</strong> ${status}</p>
                    <p><strong>${seats}</strong></p>
                    <p>Click to select this table for customer seating.</p>
                `)
                .dialog({
                    title: 'Table Information',
                    modal: true,
                    width: 300,
                    buttons: {
                        'Close': function() {
                            $(this).dialog('close');
                        }
                    }
                });
        });
    }

    // Function to set table capacities (called from template)
    window.setTableCapacities = function(capacities) {
        tableCapacities = capacities;
        initializeFormValidation();
    };

    // Initialize all functionality
    function initializeHostPage() {
        initializeTables();
        enhanceFormElements();
        initializeTableDialogs();
    }

    // Start initialization
    initializeHostPage();
});
