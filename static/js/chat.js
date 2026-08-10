/* ==========================================================================
   SmartEnrollAI
   AI Registration Assistant

   File        : chat.js
   Module      : Frontend Chat Controller

   Features:
   • ChatGPT-style new chat
   • Sidebar open / close
   • Sidebar icon mode
   • Suggestion buttons
   • User messages
   • AI messages
   • Typing animation
   • Full conversation scrolling
   • Chat history
   • Delete chat history
   • LocalStorage history
   • Enter to send
   • Shift + Enter = new line
   • Voice input
   • Copy AI response
   • Settings / Guide / Registration actions
   • Backend error visibility
   ========================================================================== */

"use strict";


/* ==========================================================================
   CHAT APPLICATION
========================================================================== */

class ChatApp {

    constructor() {

        /* ==============================================================
           DOM ELEMENTS
        ============================================================== */

        this.sidebar =
            document.getElementById("chatSidebar");

        this.sidebarToggle =
            document.getElementById("sidebarToggle");

        this.newChatButton =
            document.getElementById("newChatBtn");

        this.chatMain =
            document.getElementById("chatMain");

        this.chatContent =
            document.getElementById("chatContent");

        this.welcomeScreen =
            document.getElementById("welcomeScreen");

        this.chatMessages =
            document.getElementById("chatMessages");

        this.chatForm =
            document.getElementById("chatForm");

        this.userInput =
            document.getElementById("userInput");

        this.sendButton =
            document.getElementById("sendButton");

        this.typingIndicator =
            document.getElementById("typingIndicator");

        this.historyList =
            document.getElementById("historyList");


        /* ==============================================================
           SUGGESTION BUTTONS
        ============================================================== */

        this.registerSuggestion =
            document.getElementById("registerSuggestion");

        this.internshipSuggestion =
            document.getElementById("internshipSuggestion");

        this.eligibilitySuggestion =
            document.getElementById("eligibilitySuggestion");

        this.certificateSuggestion =
            document.getElementById("certificateSuggestion");


        /* ==============================================================
           STATE
        ============================================================== */

        this.isSending = false;

        this.chatStarted = false;

        this.conversation = [];

        this.currentChatId = null;


        /* ==============================================================
           API URL

           IMPORTANT:
           This must match your Flask POST route.

           Current value:
           /chatbot/message
        ============================================================== */

        this.apiUrl =
            "/chatbot/message";


        /* ==============================================================
           STORAGE KEYS
        ============================================================== */

        this.historyStorageKey =
            "smartEnrollChatHistory";

        this.sidebarStorageKey =
            "smartEnrollSidebarCollapsed";


        /* ==============================================================
           INITIALIZE
        ============================================================== */

        this.init();

    }


    /* ==================================================================
       INITIALIZATION
    ================================================================== */

    init() {

        this.bindEvents();

        this.setupTextarea();

        this.setupFileAttachment();

        this.setupVoiceRecognition();

        this.restoreSidebarState();

        this.loadChatHistory();

        this.prepareWelcomeScreen();

        console.log(
            "SmartEnrollAI Chat initialized successfully."
        );

    }


    /* ==================================================================
       EVENT BINDING
    ================================================================== */

    bindEvents() {

        /* --------------------------------------------------------------
           Sidebar Toggle
        -------------------------------------------------------------- */

        if (this.sidebarToggle) {

            this.sidebarToggle.addEventListener(
                "click",
                () => {

                    this.toggleSidebar();

                }
            );

        }


        /* --------------------------------------------------------------
           New Chat
        -------------------------------------------------------------- */

        if (this.newChatButton) {

            this.newChatButton.addEventListener(
                "click",
                () => {

                    this.newChat();

                }
            );

        }


        /* --------------------------------------------------------------
           Chat Form
        -------------------------------------------------------------- */

        if (this.chatForm) {

            this.chatForm.addEventListener(
                "submit",
                (event) => {

                    event.preventDefault();

                    this.sendMessage();

                }
            );

        }


        /* --------------------------------------------------------------
           Suggestion Buttons
        -------------------------------------------------------------- */

        if (this.registerSuggestion) {

            this.registerSuggestion.addEventListener(
                "click",
                () => {

                    this.useSuggestion(
                        "I want to register for an internship"
                    );

                }
            );

        }


        if (this.internshipSuggestion) {

            this.internshipSuggestion.addEventListener(
                "click",
                () => {

                    this.useSuggestion(
                        "Tell me about the internship"
                    );

                }
            );

        }


        if (this.eligibilitySuggestion) {

            this.eligibilitySuggestion.addEventListener(
                "click",
                () => {

                    this.useSuggestion(
                        "Am I eligible for the internship?"
                    );

                }
            );

        }


        if (this.certificateSuggestion) {

            this.certificateSuggestion.addEventListener(
                "click",
                () => {

                    this.useSuggestion(
                        "Tell me about internship certificates"
                    );

                }
            );

        }


        /* --------------------------------------------------------------
           Sidebar Menu
        -------------------------------------------------------------- */

        this.setupSidebarMenu();


        /* --------------------------------------------------------------
           Existing History
        -------------------------------------------------------------- */

        this.setupHistoryEvents();

    }


    /* ==================================================================
       PREPARE WELCOME SCREEN
    ================================================================== */

    prepareWelcomeScreen() {

        this.chatStarted = false;

        this.currentChatId = null;

        this.conversation = [];


        if (this.welcomeScreen) {

            this.welcomeScreen.style.display =
                "flex";

        }


        if (this.chatMessages) {

            this.chatMessages.style.display =
                "none";

            this.chatMessages.innerHTML =
                "";

        }


        if (this.chatMain) {

            this.chatMain.classList.remove(
                "chat-active"
            );

        }


        this.hideTyping();

    }


    /* ==================================================================
       SIDEBAR TOGGLE
    ================================================================== */

    toggleSidebar() {

        if (!this.sidebar) {
            return;
        }


        this.sidebar.classList.toggle(
            "collapsed"
        );


        const collapsed =
            this.sidebar.classList.contains(
                "collapsed"
            );


        localStorage.setItem(
            this.sidebarStorageKey,
            collapsed
                ? "true"
                : "false"
        );

    }


    /* ==================================================================
       RESTORE SIDEBAR
    ================================================================== */

    restoreSidebarState() {

        if (!this.sidebar) {
            return;
        }


        const saved =
            localStorage.getItem(
                this.sidebarStorageKey
            );


        if (saved === "true") {

            this.sidebar.classList.add(
                "collapsed"
            );

        }

    }


    /* ==================================================================
       NEW CHAT

       ChatGPT-style:
       - clear current messages
       - return to welcome screen
       - show app header
       - clear input
       - create a fresh chat session
    ================================================================== */

    newChat() {

        /* Stop any current typing */

        this.hideTyping();


        /* Reset state */

        this.chatStarted =
            false;

        this.conversation =
            [];

        this.currentChatId =
            null;


        /* Clear messages */

        if (this.chatMessages) {

            this.chatMessages.innerHTML =
                "";

            this.chatMessages.style.display =
                "none";

        }


        /* Show welcome */

        if (this.welcomeScreen) {

            this.welcomeScreen.style.display =
                "flex";

        }


        /* Show SmartEnrollAI header */

        if (this.chatMain) {

            this.chatMain.classList.remove(
                "chat-active"
            );

        }


        /* Reset input */

        if (this.userInput) {

            this.userInput.value =
                "";

            this.userInput.style.height =
                "auto";

            this.userInput.focus();

        }


        /* Reset button */

        this.setSendButtonState(
            false
        );


        /* Remove active history */

        if (this.historyList) {

            this.historyList
                .querySelectorAll(
                    ".history-item"
                )
                .forEach(
                    item => {

                        item.classList.remove(
                            "active"
                        );

                    }
                );

        }


        console.log(
            "New SmartEnrollAI chat created."
        );

    }


    /* ==================================================================
       START CHAT
    ================================================================== */

    startChat() {

        if (this.chatStarted) {
            return;
        }


        this.chatStarted =
            true;


        /*
           Hide welcome screen
        */

        if (this.welcomeScreen) {

            this.welcomeScreen.style.display =
                "none";

        }


        /*
           Show messages
        */

        if (this.chatMessages) {

            this.chatMessages.style.display =
                "flex";

        }


        /*
           IMPORTANT:
           Hide main SmartEnrollAI brand after
           conversation begins.

           This prevents duplicate robot
           branding at the top.
        */

        if (this.chatMain) {

            this.chatMain.classList.add(
                "chat-active"
            );

        }


        /*
           Create chat ID
        */

        if (!this.currentChatId) {

            this.currentChatId =
                "chat_" +
                Date.now();

        }


        this.scrollToBottom();

    }


    /* ==================================================================
       SUGGESTION
    ================================================================== */

    useSuggestion(text) {

        if (!this.userInput) {
            return;
        }


        this.userInput.value =
            text;


        this.autoResizeTextarea();


        this.sendMessage();

    }


    /* ==================================================================
       SEND MESSAGE
    ================================================================== */

    async sendMessage() {

        if (this.isSending) {
            return;
        }


        if (!this.userInput) {
            return;
        }


        const message =
            this.userInput.value.trim();


        if (!message) {

            this.userInput.focus();

            return;

        }


        /*
           Start Chat
        */

        this.startChat();


        /*
           Add user message immediately
        */

        this.addUserMessage(
            message
        );


        /*
           Clear input immediately
        */

        this.userInput.value =
            "";

        this.autoResizeTextarea();


        /*
           Sending state
        */

        this.isSending =
            true;


        this.setSendButtonState(
            true
        );


        /*
           Show typing
        */

        this.showTyping();


        try {

            const response =
                await this.sendToBackend(
                    message
                );


            this.hideTyping();


            this.addAIMessage(
                response
            );


            this.saveCurrentChat();


        }

        catch (error) {

            console.error(
                "SmartEnrollAI API Error:",
                error
            );


            this.hideTyping();


            /*
               IMPORTANT:
               Don't hide the real error.

               This makes backend debugging
               much easier.
            */

            this.addAIMessage(
                this.getReadableAPIError(
                    error
                )
            );


            this.saveCurrentChat();

        }

        finally {

            this.isSending =
                false;


            this.setSendButtonState(
                false
            );


            if (this.userInput) {

                this.userInput.focus();

            }

        }

    }


    /* ==================================================================
       BACKEND API
    ================================================================== */

    async sendToBackend(message) {

        console.log(
            "Sending message to:",
            this.apiUrl
        );


        const response =
            await fetch(
                this.apiUrl,
                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json",

                        "Accept":
                            "application/json"

                    },

                    credentials:
                        "same-origin",

                    body:
                        JSON.stringify({

                            message:
                                message

                        })

                }
            );


        /*
           Get response content safely.
        */

        const contentType =
            response.headers.get(
                "content-type"
            ) || "";


        let data;


        if (
            contentType.includes(
                "application/json"
            )
        ) {

            data =
                await response.json();

        }

        else {

            const text =
                await response.text();


            console.error(
                "Non-JSON backend response:",
                text
            );


            throw new Error(
                `Server returned non-JSON response (${response.status}).`
            );

        }


        console.log(
            "Backend response:",
            data
        );


        /*
           HTTP error
        */

        if (!response.ok) {

            const backendError =
                data.error ||
                data.message ||
                data.response ||
                `Server returned ${response.status}`;


            throw new Error(
                backendError
            );

        }


        /*
           Support common Flask
           response names.
        */

        const aiMessage =
            data.response ||
            data.reply ||
            data.answer ||
            data.message ||
            data.bot_response;


        if (
            typeof aiMessage !==
            "string" ||
            !aiMessage.trim()
        ) {

            console.error(
                "Unknown backend response format:",
                data
            );


            throw new Error(
                "Backend returned no AI response."
            );

        }


        return aiMessage;

    }


    /* ==================================================================
       API ERROR MESSAGE
    ================================================================== */

    getReadableAPIError(error) {

        const message =
            error &&
            error.message
                ? error.message
                : "Unknown server error.";


        console.error(
            "Readable API error:",
            message
        );


        return (
            "⚠️ I couldn't get a response from the AI server.\n\n" +
            "**Technical details:** " +
            message +
            "\n\n" +
            "Please check the Flask chatbot route and server console."
        );

    }


    /* ==================================================================
       ADD USER MESSAGE
    ================================================================== */

    addUserMessage(message) {

        if (!this.chatMessages) {
            return;
        }


        const article =
            document.createElement(
                "article"
            );


        article.className =
            "message user-message";


        article.innerHTML = `

            <div class="message-avatar user-avatar-message">

                <i class="bi bi-person-fill"></i>

            </div>

            <div class="message-content">

                <div class="message-header">

                    <span class="sender-name">
                        You
                    </span>

                    <span class="message-time">
                        ${this.getCurrentTime()}
                    </span>

                </div>

                <div class="message-bubble user-bubble">

                    ${this.escapeHTML(message)}

                </div>

            </div>

        `;


        this.chatMessages.appendChild(
            article
        );


        this.conversation.push({

            role: "user",

            message: message,

            time:
                new Date().toISOString()

        });


        this.scrollToBottom();

    }


    /* ==================================================================
       ADD AI MESSAGE
    ================================================================== */

    addAIMessage(message) {

        if (!this.chatMessages) {
            return;
        }


        const article =
            document.createElement(
                "article"
            );


        article.className =
            "message ai-message";


        article.innerHTML = `

            <div class="message-avatar ai-avatar">

                <i class="bi bi-robot"></i>

            </div>

            <div class="message-content">

                <div class="message-header">

                    <span class="sender-name">
                        SmartEnrollAI
                    </span>

                    <span class="message-time">
                        ${this.getCurrentTime()}
                    </span>

                </div>

                <div class="message-bubble ai-bubble">

                    ${this.formatAIResponse(message)}

                </div>

                <div class="message-actions">

                    <button
                        type="button"
                        class="message-action-btn copy-btn"
                        title="Copy response">

                        <i class="bi bi-copy"></i>

                    </button>

                </div>

            </div>

        `;


        this.chatMessages.appendChild(
            article
        );


        const copyButton =
            article.querySelector(
                ".copy-btn"
            );


        if (copyButton) {

            copyButton.addEventListener(
                "click",
                () => {

                    this.copyMessage(
                        message,
                        copyButton
                    );

                }
            );

        }


        this.conversation.push({

            role: "assistant",

            message: message,

            time:
                new Date().toISOString()

        });


        this.scrollToBottom();

    }


    /* ==================================================================
       FORMAT AI RESPONSE
    ================================================================== */

    formatAIResponse(message) {

        if (!message) {
            return "";
        }


        let text =
            this.escapeHTML(
                String(message)
            );


        /*
           Bold
           **text**
        */

        text =
            text.replace(
                /\*\*(.*?)\*\*/g,
                "<strong>$1</strong>"
            );


        /*
           Convert URLs into links
        */

        text =
            text.replace(
                /(https?:\/\/[^\s<]+)/g,
                '<a href="$1" target="_blank" rel="noopener noreferrer">$1</a>'
            );


        /*
           Preserve line breaks
        */

        text =
            text.replace(
                /\r?\n/g,
                "<br>"
            );


        return text;

    }


    /* ==================================================================
       TYPING INDICATOR
    ================================================================== */

    showTyping() {

        if (!this.typingIndicator) {
            return;
        }


        this.typingIndicator.style.display =
            "flex";


        this.scrollToBottom();

    }


    hideTyping() {

        if (!this.typingIndicator) {
            return;
        }


        this.typingIndicator.style.display =
            "none";

    }


    /* ==================================================================
       SEND BUTTON
    ================================================================== */

    setSendButtonState(
        loading
    ) {

        if (!this.sendButton) {
            return;
        }


        if (loading) {

            this.sendButton.disabled =
                true;


            this.sendButton.classList.add(
                "loading"
            );


            this.sendButton.innerHTML = `

                <span class="button-spinner"></span>

            `;

        }

        else {

            this.sendButton.disabled =
                false;


            this.sendButton.classList.remove(
                "loading"
            );


            this.sendButton.innerHTML = `

                <i class="bi bi-send-fill"></i>

            `;

        }

    }


    /* ==================================================================
       AUTO SCROLL

       Always scroll to the actual bottom.
    ================================================================== */

    scrollToBottom() {

        if (!this.chatMessages) {
            return;
        }


        requestAnimationFrame(
            () => {

                this.chatMessages.scrollTop =
                    this.chatMessages.scrollHeight;

            }
        );


        /*
           Second scroll after browser
           layout is completely updated.
        */

        setTimeout(
            () => {

                if (this.chatMessages) {

                    this.chatMessages.scrollTop =
                        this.chatMessages.scrollHeight;

                }

            },
            50
        );

    }


    /* ==================================================================
       TEXTAREA
    ================================================================== */

    setupTextarea() {

        if (!this.userInput) {
            return;
        }


        this.userInput.addEventListener(
            "input",
            () => {

                this.autoResizeTextarea();

            }
        );


        this.userInput.addEventListener(
            "keydown",
            (event) => {

                /*
                   Enter = Send
                   Shift + Enter = New line
                */

                if (
                    event.key === "Enter" &&
                    !event.shiftKey
                ) {

                    event.preventDefault();

                    this.sendMessage();

                }

            }
        );

    }


    /* ==================================================================
       AUTO RESIZE TEXTAREA
    ================================================================== */

    autoResizeTextarea() {

        if (!this.userInput) {
            return;
        }


        this.userInput.style.height =
            "auto";


        const maxHeight =
            130;


        this.userInput.style.height =
            Math.min(
                this.userInput.scrollHeight,
                maxHeight
            ) + "px";

    }


    /* ==================================================================
       COPY MESSAGE
    ================================================================== */

    async copyMessage(
        message,
        button
    ) {

        try {

            await navigator.clipboard.writeText(
                message
            );


            const original =
                button.innerHTML;


            button.innerHTML =
                '<i class="bi bi-check-lg"></i>';


            setTimeout(
                () => {

                    button.innerHTML =
                        original;

                },
                1500
            );

        }

        catch (error) {

            console.error(
                "Copy failed:",
                error
            );

        }

    }

    /* ==================================================================
    FILE ATTACHMENT
    ================================================================== */

    setupFileAttachment() {

    /*
       Find the existing attach button
       from chat.html
    */

    const attachButton =
        document.querySelector(".input-action:not(.voice-btn)");


    if (!attachButton) {

        console.warn(
            "SmartEnrollAI: Attach button not found."
        );

        return;

    }


    /*
       Create hidden file input dynamically.

       No change required in chat.html.
    */

    const fileInput =
        document.createElement("input");


    fileInput.type =
        "file";


    fileInput.id =
        "chatFileInput";


    fileInput.hidden =
        true;


    /*
       Allowed file types.

       You can add/remove extensions later.
    */

    fileInput.accept =
        ".pdf,.doc,.docx,.txt,.csv,.xlsx,.xls,.png,.jpg,.jpeg";


    /*
       Add file input to page.
    */

    document.body.appendChild(
        fileInput
    );


    /*
       Selected file state
    */

    this.selectedFile =
        null;


    /*
       Attach button click
    */

    attachButton.addEventListener(
        "click",
        () => {

            /*
               Do not open file picker
               while AI is responding.
            */

            if (this.isSending) {

                return;

            }


            fileInput.click();

        }
    );


    /*
       File selected
    */

    fileInput.addEventListener(
        "change",
        () => {

            const file =
                fileInput.files[0];


            /*
               No file selected
            */

            if (!file) {

                return;

            }


            /*
               Maximum file size:
               10 MB
            */

            const maxSize =
                10 * 1024 * 1024;


            if (file.size > maxSize) {

                alert(
                    "File is too large. Maximum allowed size is 10 MB."
                );


                fileInput.value =
                    "";


                return;

            }


            /*
               Save selected file
            */

            this.selectedFile =
                file;


            /*
               Show attachment UI
            */

            this.showSelectedFile(
                file
            );


            console.log(
                "Selected file:",
                file.name
            );

        }
    );

}


/* ==================================================================
   SHOW SELECTED FILE
================================================================== */
    showSelectedFile(file) {

    /*
       Find existing attachment preview
    */

    let attachmentPreview =
        document.getElementById(
            "attachmentPreview"
        );


    /*
       Create preview if it doesn't exist
    */

    if (!attachmentPreview) {

        attachmentPreview =
            document.createElement(
                "div"
            );


        attachmentPreview.id =
            "attachmentPreview";


        attachmentPreview.className =
            "attachment-preview";


        /*
           Put it above the input form.
        */

        const inputArea =
            document.querySelector(
                ".chat-input-area"
            );


        if (inputArea) {

            inputArea.insertBefore(
                attachmentPreview,
                inputArea.firstChild
            );

        }

    }


    /*
       File icon
    */

    const extension =
        file.name
            .split(".")
            .pop()
            .toLowerCase();


    let icon =
        "bi-file-earmark";


    if (extension === "pdf") {

        icon =
            "bi-file-earmark-pdf";

    }

    else if (
        extension === "doc" ||
        extension === "docx"
    ) {

        icon =
            "bi-file-earmark-word";

    }

    else if (
        extension === "xls" ||
        extension === "xlsx" ||
        extension === "csv"
    ) {

        icon =
            "bi-file-earmark-spreadsheet";

    }

    else if (
        extension === "png" ||
        extension === "jpg" ||
        extension === "jpeg"
    ) {

        icon =
            "bi-file-earmark-image";

    }

    else if (extension === "txt") {

        icon =
            "bi-file-earmark-text";

    }


    /*
       File size
    */

    const fileSize =
        this.formatFileSize(
            file.size
        );


    /*
       Render attachment
    */

    attachmentPreview.innerHTML = `

        <div class="attachment-file">

            <div class="attachment-icon">

                <i class="bi ${icon}"></i>

            </div>

            <div class="attachment-details">

                <div class="attachment-name">

                    ${this.escapeHTML(file.name)}

                </div>

                <div class="attachment-size">

                    ${fileSize}

                </div>

            </div>

            <button
                type="button"
                class="attachment-remove"
                id="removeAttachment"
                title="Remove file"
                aria-label="Remove file">

                <i class="bi bi-x-lg"></i>

            </button>

        </div>

    `;


    /*
       Remove file button
    */

    const removeButton =
        attachmentPreview.querySelector(
            "#removeAttachment"
        );


    if (removeButton) {

        removeButton.addEventListener(
            "click",
            () => {

                this.removeSelectedFile();

            }
        );

    }

}


/* ==================================================================
   REMOVE SELECTED FILE
================================================================== */

    removeSelectedFile() {

    this.selectedFile =
        null;


    /*
       Remove preview
    */

    const attachmentPreview =
        document.getElementById(
            "attachmentPreview"
        );


    if (attachmentPreview) {

        attachmentPreview.remove();

    }


    /*
       Reset hidden file input
    */

    const fileInput =
        document.getElementById(
            "chatFileInput"
        );


    if (fileInput) {

        fileInput.value =
            "";

    }


    console.log(
        "Attachment removed."
    );

}


/* ==================================================================
   FORMAT FILE SIZE
================================================================== */

    formatFileSize(bytes) {

    if (!bytes) {

        return "0 KB";

    }


    const units = [
        "Bytes",
        "KB",
        "MB",
        "GB"
    ];


    const index =
        Math.floor(
            Math.log(bytes) /
            Math.log(1024)
        );


    const size =
        bytes /
        Math.pow(
            1024,
            index
        );


    return (
        Math.round(
            size * 100
        ) / 100
        +
        " " +
        units[index]
    );

}


    /* ==================================================================
    SIDEBAR MENU
    ================================================================== */

    setupSidebarMenu() {

    const menuItems = document.querySelectorAll(
        ".sidebar-item"
    );

    if (!menuItems.length) {

        console.warn(
            "SmartEnrollAI: No sidebar items found."
        );

        return;

    }


    menuItems.forEach((item) => {

        item.addEventListener("click", (event) => {

            event.preventDefault();
            event.stopPropagation();


            const menuId = item.id;

            console.log(
                "Sidebar clicked:",
                menuId
            );


            /* -----------------------------------------
               Remove active state
            ----------------------------------------- */

            menuItems.forEach((menu) => {

                menu.classList.remove("active");

            });


            /* -----------------------------------------
               Add active state
            ----------------------------------------- */

            item.classList.add("active");


            /* -----------------------------------------
               Handle menu
            ----------------------------------------- */

            this.handleMenuClick(menuId);

        });

    });


    console.log(
        "SmartEnrollAI sidebar initialized:",
        menuItems.length,
        "items"
    );

}


    /* ==================================================================
       SIDEBAR ACTIONS
    ================================================================== */

    handleMenuClick(id) {

    console.log(
        "Handling sidebar menu:",
        id
    );


    switch (id) {

        case "menuAssistant":

            this.removeFeaturePanel();

            this.showChatAssistant();

            break;


        case "menuRegistration":

            this.showFeatureMessage(
                "My Registration",
                "View your internship registration details, application status and submitted information."
            );

            break;


        case "menuGuide":

            this.showFeatureMessage(
                "Internship Guide",
                "Explore internship details, eligibility requirements, duration, projects and submission guidelines."
            );

            break;


        case "menuCertificate":

            this.showFeatureMessage(
                "Certificates",
                "Check certificate requirements, eligibility and information about internship completion certificates."
            );

            break;


        case "menuSettings":

            this.showSettings();

            break;


        default:

            console.warn(
                "Unknown sidebar menu:",
                id
            );

            break;

    }

}


    /* ==================================================================
       SHOW ASSISTANT
    ================================================================== */

    showChatAssistant() {

        if (!this.chatStarted) {

            if (this.welcomeScreen) {

                this.welcomeScreen.style.display =
                    "flex";

            }

        }


        if (this.chatMain) {

            this.chatMain.classList.toggle(
                "chat-active",
                this.chatStarted
            );

        }


        if (this.userInput) {

            this.userInput.focus();

        }

    }


    /* ==================================================================
       FEATURE PANEL

       Created dynamically so chat.html
       does not need to change.
    ================================================================== */

    showFeatureMessage(
        title,
        description
    ) {

        this.removeFeaturePanel();


        const panel =
            document.createElement(
                "div"
            );


        panel.className =
            "smart-feature-panel";


        panel.innerHTML = `

            <div class="smart-feature-card">

                <button
                    type="button"
                    class="smart-feature-close"
                    aria-label="Close">

                    <i class="bi bi-x-lg"></i>

                </button>

                <div class="smart-feature-icon">

                    <i class="bi bi-stars"></i>

                </div>

                <h2>
                    ${this.escapeHTML(title)}
                </h2>

                <p>
                    ${this.escapeHTML(description)}
                </p>

                <button
                    type="button"
                    class="smart-feature-chat">

                    <i class="bi bi-chat-dots"></i>

                    Ask SmartEnrollAI

                </button>

            </div>

        `;


        document.body.appendChild(
            panel
        );


        panel
            .querySelector(
                ".smart-feature-close"
            )
            .addEventListener(
                "click",
                () => {

                    panel.remove();

                }
            );


        panel
            .querySelector(
                ".smart-feature-chat"
            )
            .addEventListener(
                "click",
                () => {

                    panel.remove();

                    this.showChatAssistant();

                }
            );

    }


    /* ==================================================================
       SETTINGS
    ================================================================== */

    showSettings() {

        this.removeFeaturePanel();


        const panel =
            document.createElement(
                "div"
            );


        panel.className =
            "smart-feature-panel";


        panel.innerHTML = `

            <div class="smart-feature-card settings-card">

                <button
                    type="button"
                    class="smart-feature-close">

                    <i class="bi bi-x-lg"></i>

                </button>

                <div class="smart-feature-icon">

                    <i class="bi bi-gear"></i>

                </div>

                <h2>
                    Settings
                </h2>

                <div class="setting-row">

                    <div>

                        <strong>
                            Enter to send
                        </strong>

                        <small>
                            Press Enter to send a message
                        </small>

                    </div>

                    <input
                        type="checkbox"
                        id="enterToSendSetting"
                        checked
                    >

                </div>

                <div class="setting-row">

                    <div>

                        <strong>
                            Voice Input
                        </strong>

                        <small>
                            Use microphone input
                        </small>

                    </div>

                    <input
                        type="checkbox"
                        id="voiceSetting"
                        checked
                    >

                </div>

                <button
                    type="button"
                    class="smart-feature-chat"
                    id="clearHistoryButton">

                    <i class="bi bi-trash3"></i>

                    Clear Chat History

                </button>

            </div>

        `;


        document.body.appendChild(
            panel
        );


        panel
            .querySelector(
                ".smart-feature-close"
            )
            .addEventListener(
                "click",
                () => {

                    panel.remove();

                }
            );


        panel
            .querySelector(
                "#clearHistoryButton"
            )
            .addEventListener(
                "click",
                () => {

                    this.clearAllHistory();

                    panel.remove();

                }
            );

    }


    /* ==================================================================
       REMOVE FEATURE PANEL
    ================================================================== */

    removeFeaturePanel() {

        const existing =
            document.querySelector(
                ".smart-feature-panel"
            );


        if (existing) {

            existing.remove();

        }

    }


    /* ==================================================================
       CHAT HISTORY
    ================================================================== */

    saveCurrentChat() {

        if (
            !this.currentChatId ||
            this.conversation.length === 0
        ) {

            return;

        }


        let history =
            this.getStoredHistory();


        const firstUserMessage =
            this.conversation.find(
                item =>
                    item.role === "user"
            );


        const title =
            firstUserMessage
                ? this.truncateText(
                    firstUserMessage.message,
                    42
                )
                : "New Chat";


        const chatObject = {

            id:
                this.currentChatId,

            title:
                title,

            updatedAt:
                new Date().toISOString(),

            messages:
                this.conversation

        };


        const existingIndex =
            history.findIndex(
                chat =>
                    chat.id ===
                    this.currentChatId
            );


        if (existingIndex >= 0) {

            history[existingIndex] =
                chatObject;

        }

        else {

            history.unshift(
                chatObject
            );

        }


        /*
           Keep latest 30 chats.
        */

        history =
            history.slice(
                0,
                30
            );


        localStorage.setItem(
            this.historyStorageKey,
            JSON.stringify(history)
        );


        this.renderHistory();

    }


    /* ==================================================================
       GET HISTORY
    ================================================================== */

    getStoredHistory() {

        try {

            const saved =
                localStorage.getItem(
                    this.historyStorageKey
                );


            if (!saved) {

                return [];

            }


            const history =
                JSON.parse(saved);


            return Array.isArray(history)
                ? history
                : [];

        }

        catch (error) {

            console.error(
                "History loading error:",
                error
            );


            return [];

        }

    }


    /* ==================================================================
       LOAD HISTORY
    ================================================================== */

    loadChatHistory() {

        this.renderHistory();

    }


    /* ==================================================================
       RENDER HISTORY
    ================================================================== */

    renderHistory() {

        if (!this.historyList) {
            return;
        }


        const history =
            this.getStoredHistory();


        /*
           Remove old dynamic items.
        */

        this.historyList.innerHTML =
            "";


        if (history.length === 0) {

            const empty =
                document.createElement(
                    "div"
                );


            empty.className =
                "history-empty";


            empty.innerHTML = `

                <i class="bi bi-chat-square-text"></i>

                <span>
                    No recent chats
                </span>

            `;


            this.historyList.appendChild(
                empty
            );


            return;

        }


        history.forEach(
            chat => {

                const item =
                    document.createElement(
                        "div"
                    );


                item.className =
                    "history-item";


                if (
                    chat.id ===
                    this.currentChatId
                ) {

                    item.classList.add(
                        "active"
                    );

                }


                item.dataset.chatId =
                    chat.id;


                item.innerHTML = `

                    <i class="bi bi-chat-left-text"></i>

                    <span class="history-name">

                        ${this.escapeHTML(chat.title)}

                    </span>

                    <button
                        type="button"
                        class="history-delete"
                        title="Delete chat"
                        aria-label="Delete chat">

                        <i class="bi bi-trash3"></i>

                    </button>

                `;


                /*
                   Open chat
                */

                item.addEventListener(
                    "click",
                    (event) => {

                        if (
                            event.target.closest(
                                ".history-delete"
                            )
                        ) {

                            return;

                        }


                        this.openHistoryChat(
                            chat.id
                        );

                    }
                );


                /*
                   Delete chat
                */

                const deleteButton =
                    item.querySelector(
                        ".history-delete"
                    );


                deleteButton.addEventListener(
                    "click",
                    (event) => {

                        event.stopPropagation();

                        this.deleteHistoryChat(
                            chat.id
                        );

                    }
                );


                this.historyList.appendChild(
                    item
                );

            }
        );

    }


    /* ==================================================================
       HISTORY EVENTS
    ================================================================== */

    setupHistoryEvents() {

        /*
           Dynamic history items are handled
           directly inside renderHistory().
        */

    }


    /* ==================================================================
       OPEN HISTORY CHAT
    ================================================================== */

    openHistoryChat(chatId) {

        const history =
            this.getStoredHistory();


        const chat =
            history.find(
                item =>
                    item.id === chatId
            );


        if (!chat) {
            return;
        }


        this.currentChatId =
            chat.id;


        this.conversation =
            Array.isArray(chat.messages)
                ? chat.messages
                : [];


        this.chatStarted =
            true;


        /*
           Hide welcome
        */

        if (this.welcomeScreen) {

            this.welcomeScreen.style.display =
                "none";

        }


        /*
           Show messages
        */

        if (this.chatMessages) {

            this.chatMessages.innerHTML =
                "";

            this.chatMessages.style.display =
                "flex";

        }


        /*
           Hide top brand
        */

        if (this.chatMain) {

            this.chatMain.classList.add(
                "chat-active"
            );

        }


        /*
           Rebuild complete conversation
        */

        this.conversation.forEach(
            item => {

                if (
                    item.role ===
                    "user"
                ) {

                    this.renderStoredUserMessage(
                        item
                    );

                }

                else if (
                    item.role ===
                    "assistant"
                ) {

                    this.renderStoredAIMessage(
                        item
                    );

                }

            }
        );


        this.renderHistory();

        this.scrollToBottom();

    }


    /* ==================================================================
       RENDER STORED USER MESSAGE
    ================================================================== */

    renderStoredUserMessage(item) {

        if (!this.chatMessages) {
            return;
        }


        const article =
            document.createElement(
                "article"
            );


        article.className =
            "message user-message";


        article.innerHTML = `

            <div class="message-avatar user-avatar-message">

                <i class="bi bi-person-fill"></i>

            </div>

            <div class="message-content">

                <div class="message-header">

                    <span class="sender-name">
                        You
                    </span>

                    <span class="message-time">
                        ${this.formatStoredTime(item.time)}
                    </span>

                </div>

                <div class="message-bubble user-bubble">

                    ${this.escapeHTML(item.message)}

                </div>

            </div>

        `;


        this.chatMessages.appendChild(
            article
        );

    }


    /* ==================================================================
       RENDER STORED AI MESSAGE
    ================================================================== */

    renderStoredAIMessage(item) {

        if (!this.chatMessages) {
            return;
        }


        const article =
            document.createElement(
                "article"
            );


        article.className =
            "message ai-message";


        article.innerHTML = `

            <div class="message-avatar ai-avatar">

                <i class="bi bi-robot"></i>

            </div>

            <div class="message-content">

                <div class="message-header">

                    <span class="sender-name">
                        SmartEnrollAI
                    </span>

                    <span class="message-time">
                        ${this.formatStoredTime(item.time)}
                    </span>

                </div>

                <div class="message-bubble ai-bubble">

                    ${this.formatAIResponse(item.message)}

                </div>

            </div>

        `;


        this.chatMessages.appendChild(
            article
        );

    }


    /* ==================================================================
       DELETE ONE HISTORY CHAT
    ================================================================== */

    deleteHistoryChat(chatId) {

        const history =
            this.getStoredHistory();


        const filtered =
            history.filter(
                chat =>
                    chat.id !== chatId
            );


        localStorage.setItem(
            this.historyStorageKey,
            JSON.stringify(filtered)
        );


        /*
           If current chat was deleted,
           create a fresh chat.
        */

        if (
            this.currentChatId ===
            chatId
        ) {

            this.newChat();

        }


        this.renderHistory();

    }


    /* ==================================================================
       CLEAR ALL HISTORY
    ================================================================== */

    clearAllHistory() {

        localStorage.removeItem(
            this.historyStorageKey
        );


        this.renderHistory();


        this.newChat();

    }


    /* ==================================================================
       HISTORY TRUNCATION
    ================================================================== */

    truncateText(
        text,
        maxLength
    ) {

        if (!text) {
            return "New Chat";
        }


        const clean =
            String(text).trim();


        if (
            clean.length <=
            maxLength
        ) {

            return clean;

        }


        return (
            clean.substring(
                0,
                maxLength
            ) +
            "..."
        );

    }


    /* ==================================================================
       STORED TIME
    ================================================================== */

    formatStoredTime(
        value
    ) {

        if (!value) {

            return "";

        }


        const date =
            new Date(value);


        if (
            Number.isNaN(
                date.getTime()
            )
        ) {

            return "";

        }


        return date.toLocaleTimeString(
            [],
            {
                hour: "2-digit",
                minute: "2-digit"
            }
        );

    }


    /* ==================================================================
       VOICE RECOGNITION
    ================================================================== */

    setupVoiceRecognition() {

        const voiceButton =
            document.querySelector(
                ".voice-btn"
            );


        if (!voiceButton) {
            return;
        }


        const SpeechRecognition =
            window.SpeechRecognition ||
            window.webkitSpeechRecognition;


        if (!SpeechRecognition) {

            voiceButton.title =
                "Voice input is not supported by this browser";

            return;

        }


        const recognition =
            new SpeechRecognition();


        recognition.lang =
            "en-US";


        recognition.continuous =
            false;


        recognition.interimResults =
            false;


        voiceButton.addEventListener(
            "click",
            () => {

                try {

                    recognition.start();

                    voiceButton.classList.add(
                        "active"
                    );

                }

                catch (error) {

                    console.log(
                        "Voice recognition is already running."
                    );

                }

            }
        );


        recognition.onresult =
            (event) => {

                const transcript =
                    event.results[0][0].transcript;


                if (this.userInput) {

                    this.userInput.value =
                        transcript;

                    this.autoResizeTextarea();

                    this.userInput.focus();

                }

            };


        recognition.onend =
            () => {

                voiceButton.classList.remove(
                    "active"
                );

            };


        recognition.onerror =
            (event) => {

                console.error(
                    "Voice recognition error:",
                    event.error
                );


                voiceButton.classList.remove(
                    "active"
                );

            };

    }


    /* ==================================================================
       CURRENT TIME
    ================================================================== */

    getCurrentTime() {

        return new Date().toLocaleTimeString(
            [],
            {
                hour: "2-digit",
                minute: "2-digit"
            }
        );

    }


    /* ==================================================================
       HTML ESCAPE
    ================================================================== */

    escapeHTML(text) {

        const div =
            document.createElement(
                "div"
            );


        div.textContent =
            text == null
                ? ""
                : String(text);


        return div.innerHTML;

    }

}


/* ==========================================================================
   START APPLICATION
========================================================================== */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        window.smartEnrollChat =
            new ChatApp();

    }
);