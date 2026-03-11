(function () {

  const usernameModal = document.getElementById("usernameModal")
  const usernameInput = document.getElementById("usernameInput")
  const joinBtn = document.getElementById("joinBtn")

  const messagesEl = document.getElementById("messages")
  const messageInput = document.getElementById("messageInput")
  const sendBtn = document.getElementById("sendBtn")

  const typingIndicatorEl = document.getElementById("typingIndicator")

  let ws = null
  let username = null

  const typingUsers = new Set()
  let typingTimeout = null
  const typingDebounce = 1500
  let typingSent = false


  /* -----------------------------
      MESSAGE RENDERING
  ------------------------------ */

  function appendMessage({ username: u, message, timestamp }, self = false) {

    const wrap = document.createElement("div")

    const bubble = document.createElement("div")
    bubble.className = "bubble" + (self ? " self" : "")
    bubble.textContent = message

    const meta = document.createElement("div")
    meta.className = "meta"
    meta.textContent = `${u} • ${new Date(timestamp).toLocaleString()}`

    wrap.appendChild(bubble)
    wrap.appendChild(meta)

    messagesEl.appendChild(wrap)
    messagesEl.scrollTop = messagesEl.scrollHeight
  }


  function appendNotification(message) {

    const n = document.createElement("div")
    n.className = "notification"
    n.textContent = message

    messagesEl.appendChild(n)
    messagesEl.scrollTop = messagesEl.scrollHeight
  }



  /* -----------------------------
        HANDLE SERVER MESSAGES
  ------------------------------ */

  function handleMessage(e) {

    try {

      const data = JSON.parse(e.data)

      if (data.type === "history") {

        data.messages.forEach(m =>
          appendMessage(m, m.username === username)
        )

      }

      else if (data.type === "message") {

        appendMessage(data, data.username === username)

        removeTypingUser(data.username)

      }

      else if (data.type === "notification") {

        appendNotification(data.message)

      }

      else if (data.type === "typing") {

        if (data.username === username) return

        if (data.status)
          addTypingUser(data.username)
        else
          removeTypingUser(data.username)

      }

    } catch (err) {

      console.error("Invalid message received:", err)

    }

  }



  /* -----------------------------
      WEBSOCKET CONNECTION
  ------------------------------ */

  function connectSocket(name) {

    const protocol = location.protocol === "https:" ? "wss" : "ws"

    ws = new WebSocket(`${protocol}://${location.host}/ws?username=${encodeURIComponent(name)}`)


    ws.addEventListener("open", () => {

      appendNotification("Connected to chat server")

    })


    ws.addEventListener("message", handleMessage)


    ws.addEventListener("close", () => {

      appendNotification("Disconnected from server")

    })


    ws.addEventListener("error", () => {

      appendNotification("WebSocket connection error")

    })

  }



  /* -----------------------------
        JOIN CHAT
  ------------------------------ */

  joinBtn.addEventListener("click", () => {

    const val = usernameInput.value.trim()

    if (!val) return

    username = val

    usernameModal.style.display = "none"

    connectSocket(username)

  })



  usernameInput.addEventListener("keydown", (e) => {

    if (e.key === "Enter")
      joinBtn.click()

  })


  usernameInput.focus()



  /* -----------------------------
        SEND MESSAGE
  ------------------------------ */

  sendBtn.addEventListener("click", () => {

    const msg = messageInput.value.trim()

    if (!msg) return

    if (!ws || ws.readyState !== WebSocket.OPEN) {

      appendNotification("Connection not ready")
      return

    }

    ws.send(msg)

    messageInput.value = ""

    typingSent = false
    sendTyping(false)

  })



  messageInput.addEventListener("keydown", (e) => {

    if (e.key === "Enter") {

      e.preventDefault()
      sendBtn.click()

    }

  })



  /* -----------------------------
        TYPING INDICATOR
  ------------------------------ */

  messageInput.addEventListener("input", () => {

    if (!typingSent) {

      typingSent = true
      sendTyping(true)

    }

    scheduleStopTyping()

  })



  function sendTyping(status) {

    if (!ws || ws.readyState !== WebSocket.OPEN) return

    try {

      ws.send(JSON.stringify({
        type: "typing",
        status: !!status
      }))

    } catch (e) { }

  }



  function scheduleStopTyping() {

    if (typingTimeout)
      clearTimeout(typingTimeout)

    typingTimeout = setTimeout(() => {

      typingSent = false
      sendTyping(false)

    }, typingDebounce)

  }



  /* -----------------------------
      TYPING UI RENDER
  ------------------------------ */

  function renderTyping() {

    if (!typingIndicatorEl) return

    if (typingUsers.size === 0) {

      typingIndicatorEl.classList.remove("show")

      setTimeout(() => {

        typingIndicatorEl.style.display = "none"
        typingIndicatorEl.textContent = ""

      }, 220)

      return
    }


    const names = Array.from(typingUsers)

    let text = ""

    if (names.length === 1)
      text = `${names[0]} is typing...`

    else if (names.length === 2)
      text = `${names[0]} and ${names[1]} are typing...`

    else
      text = `${names[0]} and ${names.length - 1} others are typing...`


    typingIndicatorEl.textContent = text

    typingIndicatorEl.style.display = "block"

    requestAnimationFrame(() =>
      typingIndicatorEl.classList.add("show")
    )

  }



  function addTypingUser(name) {

    typingUsers.add(name)
    renderTyping()

  }



  function removeTypingUser(name) {

    typingUsers.delete(name)
    renderTyping()

  }

})();