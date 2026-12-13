import React, { useState, useEffect, useRef } from "react"

const AITutor: React.FC = () => {
  const [messages, setMessages] = useState<Array<{role: string; content: string}>>([])
  const [loading, setLoading] = useState(false)

  const handleSend = () => {
    setLoading(true)
    // Simulate API call
    setTimeout(() => {
      setMessages([...messages, { role: "user", content: "Sample question" }])
      setLoading(false)
    }, 1000)
  }

  return (
    <div className="ai-tutor">
      <h2>AI Tutor</h2>
      <div className="messages-container">
        {messages.map((msg, index) => (
          <div key={index} className="message user-message">
            <strong>User:</strong> {msg.content}
          </div>
        ))}
      </div>
      <div className="input-area">
        <input
          type="text"
          placeholder="Type your question about NSCT syllabus..."
          onKeyDown={handleSend}
          disabled={loading}
        />
      </div>
    </div>
  )
}

export default AITutor