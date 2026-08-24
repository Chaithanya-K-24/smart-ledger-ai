import { useState, useEffect, useRef } from "react";
import Navbar from "../components/Navbar";
import API from "../services/api";
import "../styles/chat.css";

function Chat() {
const [chatList, setChatList] = useState([]);
const [activeChat, setActiveChat] = useState(null);
const [message, setMessage] = useState("");
const [menuOpen, setMenuOpen] = useState(null);

const messagesEndRef = useRef(null);
const initialized = useRef(false);

useEffect(() => {
if (initialized.current) return;


initialized.current = true;

const savedChats =
  JSON.parse(localStorage.getItem("smartledgerChats")) || [];

if (savedChats.length > 0) {
  setChatList(savedChats);
  setActiveChat(savedChats[0].id);
} else {
  const firstChat = {
    id: Date.now(),
    title: "New Chat",
    messages: []
  };

  setChatList([firstChat]);
  setActiveChat(firstChat.id);
}


}, []);

useEffect(() => {
localStorage.setItem(
"smartledgerChats",
JSON.stringify(chatList)
);
}, [chatList]);

useEffect(() => {
messagesEndRef.current?.scrollIntoView({
behavior: "smooth"
});
}, [chatList]);

const createNewChat = () => {
const newChat = {
id: Date.now(),
title: "New Chat",
messages: []
};


setChatList((prev) => [newChat, ...prev]);
setActiveChat(newChat.id);


};

const currentChat = chatList.find(
(chat) => chat.id === activeChat
);

const deleteChat = (id) => {
const updated = chatList.filter(
(chat) => chat.id !== id
);


setChatList(updated);

if (updated.length > 0) {
  setActiveChat(updated[0].id);
} else {
  createNewChat();
}

setMenuOpen(null);


};

const renameChat = (id) => {
const value = prompt("Rename Chat");


if (!value) return;

setChatList((prev) =>
  prev.map((chat) =>
    chat.id === id
      ? {
          ...chat,
          title: value
        }
      : chat
  )
);

setMenuOpen(null);


};

const sendMessage = async () => {
if (!message.trim()) return;


const currentChatId = activeChat;

const userMessage = {
  role: "user",
  text: message
};

let updatedChats = chatList.map((chat) => {
  if (chat.id === currentChatId) {
    return {
      ...chat,
      title:
        chat.messages.length === 0
          ? message.substring(0, 30)
          : chat.title,
      messages: [...chat.messages, userMessage]
    };
  }
  return chat;
});

setChatList(updatedChats);

const currentMessage = message;
setMessage("");

try {
  const res = await API.post(
    "/api/ai/transaction-chat",
    {
      clubId: "club_001",
      message: currentMessage
    }
  );

  console.log("AI Response:", res.data);

  const aiMessage = {
    role: "assistant",
    text:
      res.data.aiReply ||
      res.data.reply ||
      "No response received."
  };

  updatedChats = updatedChats.map((chat) => {
    if (chat.id === currentChatId) {
      return {
        ...chat,
        messages: [
          ...chat.messages,
          aiMessage
        ]
      };
    }
    return chat;
  });

  setChatList(updatedChats);
} catch (error) {
  console.error(error);

  updatedChats = updatedChats.map((chat) => {
    if (chat.id === currentChatId) {
      return {
        ...chat,
        messages: [
          ...chat.messages,
          {
            role: "assistant",
            text:
              "Unable to connect with Smart Ledger AI."
          }
        ]
      };
    }
    return chat;
  });

  setChatList(updatedChats);
}


};

return (
<> <Navbar />


  <div className="chat-layout">

    <div className="chat-sidebar">

      <button
        className="new-chat-btn"
        onClick={createNewChat}
      >
        + New Chat
      </button>

      <div className="recent-title">
        Recent Chats
      </div>

      <div className="chat-history">
        {chatList.map((chat) => (
          <div
            key={chat.id}
            className={`history-item ${
              activeChat === chat.id
                ? "active-history"
                : ""
            }`}
            onClick={() =>
              setActiveChat(chat.id)
            }
          >
            <div className="history-text">
              💬 {chat.title}
            </div>

            <div
              className="history-menu"
              onClick={(e) => {
                e.stopPropagation();

                setMenuOpen(
                  menuOpen === chat.id
                    ? null
                    : chat.id
                );
              }}
            >
              ⋮
            </div>

            {menuOpen === chat.id && (
              <div className="menu-popup">
                <div
                  onClick={() =>
                    renameChat(chat.id)
                  }
                >
                  Rename
                </div>

                <div
                  onClick={() =>
                    deleteChat(chat.id)
                  }
                >
                  Delete
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

    </div>

    <div className="chat-main">

      <div className="chat-header">
        <div>
          <h2>Smart Ledger AI Assistant</h2>
          <p>
            Your intelligent financial and
            member management assistant
          </p>
        </div>
      </div>

      <div className="chat-body">

        {currentChat &&
          currentChat.messages.length === 0 && (
            <div className="welcome-screen">
              <div className="welcome-logo">
                🤖
              </div>

              <h1>
                Welcome to Smart Ledger AI
              </h1>

              <p>
                Start a new conversation
                and get instant insights.
              </p>
            </div>
          )}

        {currentChat &&
          currentChat.messages.map(
            (msg, index) => (
              <div
                key={index}
                className={
                  msg.role === "user"
                    ? "user-wrapper"
                    : "ai-wrapper"
                }
              >
                <div
                  className={
                    msg.role === "user"
                      ? "user-message"
                      : "ai-message"
                  }
                >
                  {msg.role ===
                    "assistant" && (
                    <div className="ai-title">
                      Smart Ledger AI
                    </div>
                  )}

                  <div
                    style={{
                      whiteSpace:
                        "pre-wrap"
                    }}
                  >
                    {msg.text}
                  </div>
                </div>
              </div>
            )
          )}

        <div ref={messagesEndRef}></div>

      </div>

      <div className="chat-input-container">
        <div className="chat-input-box">

          <input
            className="chat-input"
            type="text"
            placeholder="Message Smart Ledger AI..."
            value={message}
            onChange={(e) =>
              setMessage(
                e.target.value
              )
            }
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                sendMessage();
              }
            }}
          />

          <button
            className="send-btn"
            onClick={sendMessage}
          >
            ➜
          </button>

        </div>
      </div>

    </div>

  </div>
</>


);
}

export default Chat;
