/* =============================================================================
    SmartEnrollAI
    Admin JavaScript

    File        : static/js/admin.js
    Description :
        Handles:
            • Admin sidebar
            • Mobile navigation
            • Registration search
            • Program filtering
            • Status filtering
            • Clear filters
            • Dynamic visible record count
            • Empty filter state
            • Date formatting
            • Refresh functionality
            • Small UI interactions
============================================================================= */

"use strict";


/* =============================================================================
    ADMIN APPLICATION
============================================================================= */

const AdminApp = {

    /* =========================================================================
        INITIALIZE
    ========================================================================= */

    init: function () {

        this.initializeSidebar();

        this.initializeRegistrationFilters();

        this.initializeDateFormatting();

        this.initializeRefreshButtons();

        this.initializeTooltips();

        this.initializePageLoading();

    },


    /* =========================================================================
        SIDEBAR
    ========================================================================= */

    initializeSidebar: function () {

        const sidebar = document.querySelector(
            ".admin-sidebar"
        );

        const sidebarToggle = document.querySelector(
            "#sidebarToggle"
        );

        const sidebarOverlay = document.querySelector(
            "#sidebarOverlay"
        );

        if (
            !sidebar
        ) {

            return;

        }


        /*
        ---------------------------------------------------------------------
        TOGGLE SIDEBAR
        ---------------------------------------------------------------------
        */

        if (
            sidebarToggle
        ) {

            sidebarToggle.addEventListener(
                "click",
                function () {

                    sidebar.classList.toggle(
                        "sidebar-open"
                    );

                    if (
                        sidebarOverlay
                    ) {

                        sidebarOverlay.classList.toggle(
                            "active"
                        );

                    }

                }
            );

        }


        /*
        ---------------------------------------------------------------------
        CLOSE SIDEBAR WHEN OVERLAY IS CLICKED
        ---------------------------------------------------------------------
        */

        if (
            sidebarOverlay
        ) {

            sidebarOverlay.addEventListener(
                "click",
                function () {

                    sidebar.classList.remove(
                        "sidebar-open"
                    );

                    sidebarOverlay.classList.remove(
                        "active"
                    );

                }
            );

        }


        /*
        ---------------------------------------------------------------------
        CLOSE SIDEBAR ON MOBILE AFTER CLICKING A NAVIGATION LINK
        ---------------------------------------------------------------------
        */

        const sidebarLinks = document.querySelectorAll(
            ".admin-sidebar a"
        );


        sidebarLinks.forEach(
            function (
                link
            ) {

                link.addEventListener(
                    "click",
                    function () {

                        if (
                            window.innerWidth <= 992
                        ) {

                            sidebar.classList.remove(
                                "sidebar-open"
                            );

                            if (
                                sidebarOverlay
                            ) {

                                sidebarOverlay.classList.remove(
                                    "active"
                                );

                            }

                        }

                    }
                );

            }
        );

    },


    /* =========================================================================
        REGISTRATION SEARCH + FILTERS
    ========================================================================= */

    initializeRegistrationFilters: function () {

        const searchInput = document.getElementById(
            "registrationSearch"
        );

        const programFilter = document.getElementById(
            "programFilter"
        );

        const statusFilter = document.getElementById(
            "statusFilter"
        );

        const clearButton = document.getElementById(
            "clearFiltersButton"
        );

        const tableRows = document.querySelectorAll(
            ".registration-row"
        );

        const visibleCount = document.getElementById(
            "visibleRegistrationCount"
        );

        const filterEmptyState = document.getElementById(
            "filterEmptyState"
        );

        const tableWrapper = document.getElementById(
            "registrationsTableWrapper"
        );

        const noResults = document.getElementById(
            "noResults"
        );


        /*
        ---------------------------------------------------------------------
        STOP IF THIS IS NOT A REGISTRATION PAGE
        ---------------------------------------------------------------------
        */

        if (
            !tableRows.length
        ) {

            return;

        }


        /*
        ---------------------------------------------------------------------
        FILTER FUNCTION
        ---------------------------------------------------------------------
        */

        function filterRegistrations() {

            const searchValue = (
                searchInput
                    ? searchInput.value.trim().toLowerCase()
                    : ""
            );

            const selectedProgram = (
                programFilter
                    ? programFilter.value.trim().toLowerCase()
                    : ""
            );

            const selectedStatus = (
                statusFilter
                    ? statusFilter.value.trim().toLowerCase()
                    : ""
            );


            let visibleRows = 0;


            tableRows.forEach(
                function (
                    row
                ) {

                    const rowSearchData = (
                        row.dataset.search || ""
                    )
                        .toLowerCase();


                    const rowProgram = (
                        row.dataset.program || ""
                    )
                        .trim()
                        .toLowerCase();


                    const rowStatus = (
                        row.dataset.status || ""
                    )
                        .trim()
                        .toLowerCase();


                    /*
                    ---------------------------------------------------------
                    SEARCH MATCH
                    ---------------------------------------------------------
                    */

                    const matchesSearch = (

                        !searchValue

                        ||

                        rowSearchData.includes(
                            searchValue
                        )

                    );


                    /*
                    ---------------------------------------------------------
                    PROGRAM MATCH
                    ---------------------------------------------------------
                    */

                    const matchesProgram = (

                        !selectedProgram

                        ||

                        rowProgram === selectedProgram

                    );


                    /*
                    ---------------------------------------------------------
                    STATUS MATCH
                    ---------------------------------------------------------
                    */

                    const matchesStatus = (

                        !selectedStatus

                        ||

                        rowStatus === selectedStatus

                    );


                    /*
                    ---------------------------------------------------------
                    FINAL RESULT
                    ---------------------------------------------------------
                    */

                    const shouldShow = (

                        matchesSearch

                        &&

                        matchesProgram

                        &&

                        matchesStatus

                    );


                    if (
                        shouldShow
                    ) {

                        row.style.display = "";

                        visibleRows++;

                    }

                    else {

                        row.style.display = "none";

                    }

                }
            );


            /*
            -----------------------------------------------------------------
            UPDATE VISIBLE COUNT
            -----------------------------------------------------------------
            */

            if (
                visibleCount
            ) {

                visibleCount.textContent = visibleRows;

            }


            /*
            -----------------------------------------------------------------
            SHOW / HIDE EMPTY FILTER STATE
            -----------------------------------------------------------------
            */

            if (
                filterEmptyState
            ) {

                filterEmptyState.style.display = (

                    visibleRows === 0

                        ? "flex"

                        : "none"

                );

            }


            /*
            -----------------------------------------------------------------
            SUPPORT OLD REGISTRATIONS PAGE EMPTY STATE
            -----------------------------------------------------------------
            */

            if (
                noResults
            ) {

                noResults.style.display = (

                    visibleRows === 0

                        ? "flex"

                        : "none"

                );

            }


            /*
            -----------------------------------------------------------------
            OPTIONAL TABLE VISIBILITY
            -----------------------------------------------------------------
            */

            if (
                tableWrapper
            ) {

                tableWrapper.classList.toggle(
                    "has-no-results",
                    visibleRows === 0
                );

            }

        }


        /*
        ---------------------------------------------------------------------
        SEARCH INPUT
        ---------------------------------------------------------------------
        */

        if (
            searchInput
        ) {

            searchInput.addEventListener(
                "input",
                filterRegistrations
            );

        }


        /*
        ---------------------------------------------------------------------
        PROGRAM FILTER
        ---------------------------------------------------------------------
        */

        if (
            programFilter
        ) {

            programFilter.addEventListener(
                "change",
                filterRegistrations
            );

        }


        /*
        ---------------------------------------------------------------------
        STATUS FILTER
        ---------------------------------------------------------------------
        */

        if (
            statusFilter
        ) {

            statusFilter.addEventListener(
                "change",
                filterRegistrations
            );

        }


        /*
        ---------------------------------------------------------------------
        CLEAR FILTERS
        ---------------------------------------------------------------------
        */

        if (
            clearButton
        ) {

            clearButton.addEventListener(
                "click",
                function () {

                    if (
                        searchInput
                    ) {

                        searchInput.value = "";

                    }


                    if (
                        programFilter
                    ) {

                        programFilter.value = "";

                    }


                    if (
                        statusFilter
                    ) {

                        statusFilter.value = "";

                    }


                    filterRegistrations();


                    if (
                        searchInput
                    ) {

                        searchInput.focus();

                    }

                }
            );

        }


        /*
        ---------------------------------------------------------------------
        INITIAL FILTER STATE
        ---------------------------------------------------------------------
        */

        filterRegistrations();

    },


    /* =========================================================================
        DATE FORMATTING
    ========================================================================= */

    initializeDateFormatting: function () {

        const dateElements = document.querySelectorAll(

            "[data-date], [data-registration-date]"

        );


        if (
            !dateElements.length
        ) {

            return;

        }


        dateElements.forEach(
            function (
                element
            ) {

                const rawDate = (

                    element.dataset.date

                    ||

                    element.dataset.registrationDate

                    ||

                    ""

                ).trim();


                if (
                    !rawDate
                ) {

                    return;

                }


                /*
                ----------------------------------------------------------------
                AVOID MODIFYING N/A
                ----------------------------------------------------------------
                */

                if (
                    rawDate.toLowerCase() === "n/a"
                ) {

                    return;

                }


                let formattedDate = null;


                try {

                    let parsedDate = new Date(
                        rawDate
                    );


                    if (
                        Number.isNaN(
                            parsedDate.getTime()
                        )
                    ) {

                        return;

                    }


                    formattedDate = parsedDate.toLocaleDateString(
                        "en-IN",
                        {

                            day: "2-digit",
                            month: "short",
                            year: "numeric"

                        }
                    );


                    if (
                        formattedDate
                    ) {

                        element.textContent = formattedDate;

                        element.title = rawDate;

                    }

                }

                catch (
                    error
                ) {

                    console.warn(
                        "Unable to format date:",
                        rawDate
                    );

                }

            }
        );

    },


    /* =========================================================================
        REFRESH BUTTONS
    ========================================================================= */

    initializeRefreshButtons: function () {

        const refreshButtons = document.querySelectorAll(
            "[data-refresh-page]"
        );


        if (
            !refreshButtons.length
        ) {

            return;

        }


        refreshButtons.forEach(
            function (
                button
            ) {

                button.addEventListener(
                    "click",
                    function () {

                        if (
                            button.disabled
                        ) {

                            return;

                        }


                        button.disabled = true;


                        const icon = button.querySelector(
                            "i"
                        );


                        if (
                            icon
                        ) {

                            icon.classList.add(
                                "refresh-spinning"
                            );

                        }


                        window.setTimeout(
                            function () {

                                window.location.reload();

                            },
                            250
                        );

                    }
                );

            }
        );

    },


    /* =========================================================================
        BOOTSTRAP TOOLTIPS
    ========================================================================= */

    initializeTooltips: function () {

        if (
            typeof bootstrap === "undefined"
        ) {

            return;

        }


        const tooltipElements = document.querySelectorAll(
            '[data-bs-toggle="tooltip"]'
        );


        tooltipElements.forEach(
            function (
                element
            ) {

                new bootstrap.Tooltip(
                    element
                );

            }
        );

    },


    /* =========================================================================
        PAGE LOADING
    ========================================================================= */

    initializePageLoading: function () {

        document.body.classList.add(
            "admin-page-loaded"
        );

    }

};


/* =============================================================================
    DOM READY
============================================================================= */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        AdminApp.init();

    }
);


/* =============================================================================
    WINDOW RESIZE
============================================================================= */

window.addEventListener(
    "resize",
    function () {

        const sidebar = document.querySelector(
            ".admin-sidebar"
        );

        const sidebarOverlay = document.querySelector(
            "#sidebarOverlay"
        );


        /*
        ---------------------------------------------------------------------
        RESET MOBILE SIDEBAR STATE ON DESKTOP
        ---------------------------------------------------------------------
        */

        if (
            window.innerWidth > 992
        ) {

            if (
                sidebar
            ) {

                sidebar.classList.remove(
                    "sidebar-open"
                );

            }


            if (
                sidebarOverlay
            ) {

                sidebarOverlay.classList.remove(
                    "active"
                );

            }

        }

    }
);