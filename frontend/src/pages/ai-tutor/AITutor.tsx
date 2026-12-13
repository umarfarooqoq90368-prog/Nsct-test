import React, { useState, useEffect, useRef } from "react"
import {
  Button,
  Card,
  Col,
  Row,
  Typography,
  Input,
  Form,
  Alert,
  Avatar,
  InputGroup,
  AddCircle,
  MessageCircle,
  Loading,
  ErrorOutline,
  CheckCircle,
  EmptyState,
} from "antd"
import { useQueryClient } from "@tanstack/react-query"
import { Globe, Brain, Messages, Loader2, Shield, Clock } from "lucide-react"
import "./AITutor.css"

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  timestamp: string
  metadata?: {
    source_references?: Array<{
      title: string
      similarity: number
    }>
  }
}

interface AITutorProps {
  studentId?: number
  initialProgram?: string
  initialSubject?: string
  initialTopic?: string
}

const AITutor: React.FC<AITutorProps> = ({ studentId, initialProgram, initialSubject, initialTopic }) => {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [showSearchResults, setShowSearchResults] = useState(false)
  const queryClient = useQueryClient()
  const inputRef = useRef<HTMLInputElement>(null)

  // Initialize with a system message about the NSCT AI Tutor
  useEffect(() => {
    if (messages.length === 0) {
      setMessages([
        {
          id: "1",
          role: "assistant",
          content:
            "Hello! I'm your NSCT AI Tutor. I can help you study syllabus topics, explain concepts, answer questions about your courses, and generate practice questions. I'm grounded in your specific degree program syllabus.\n\nHow can I help you today?",
          timestamp: new Date().toISOString(),
        },
      ])
    }
  }, [messages.length])

  // Load chat history for the student
  useEffect(() => {
    const loadChatHistory = async () => {
      if (!studentId) return

      try {
        const res = await fetch(`/api/chat/sessions/?student_id=${studentId}`)
        const data = await res.json()

        if (data && data.sessions) {
          // Set up messages from the most recent session
          const latestSession = data.sessions[0]
          if (latestSession.messages && latestSession.messages.length > 0) {
            setMessages(
              latestSession.messages.map((msg: any) => ({
                id: msg.id,
                role: msg.message_type === "user" ? "user" : "assistant",
                content: msg.content,
                timestamp: msg.created_at,
                metadata: msg.metadata,
              }))
            )
          }
        }
      } catch (error) {
        console.error("Failed to load chat history:", error)
      }
    }

    loadChatHistory()
  }, [studentId])

  // Send message to the AI Tutor
  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()
    const trimmedInput = input.trim()

    if (!trimmedInput) return

    setLoading(true)

    // Add user message to state immediately
    setMessages((prev) => [...prev, {
      id: Date.now().toString(),
      role: "user",
      content: trimmedInput,
      timestamp: new Date().toISOString(),
    }])

    setInput("")
    inputRef.current?.focus()

    try {
      // Search for relevant syllabus content first
      const searchResults = await searchSyllabus(trimmedInput)

      // Send to AI tutor with syllabus context
      const res = await fetch("/api/tutor/query/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query: trimmedInput,
          conversation_history: messages.map((m) => ({
            role: m.role,
            content: m.content,
          })),
          syllabus_filters: {
            program: initialProgram || "",
            subject: initialSubject || "",
            topic: initialTopic || "",
          },
          source_references: searchResults,
        }),
      })

      const data = await res.json()

      if (res.ok) {
        // Add assistant response
        setMessages((prev) => [...prev, {
          id: Date.now().toString(),
          role: "assistant",
          content: data.response || "I'm processing your request...",
          timestamp: new Date().toISOString(),
          metadata: {
            source_references: data.source_references || [],
          },
        }])

        // Update chat session with new messages
        if (studentId) {
          await fetch("/api/chat/sessions/save/", {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              session_id: messages[messages.length - 1]?.id,
              messages: messages.concat([
                {
                  role: "assistant",
                  content: data.response || "",
                }
              ]).map((m: any) => ({
                id: m.id,
                message_type: m.role,
                content: m.content,
                metadata: m.metadata,
              })),
            }),
          })
        }
      } else {
        // Show error
        setMessages((prev) => [...prev, {
          id: Date.now().toString(),
          role: "assistant",
          content: `Error: ${data.error || "Unknown error occurred"}`,
          timestamp: new Date().toISOString(),
        }])
      }
    } catch (error) {
      console.error("AI Tutor error:", error)
      setMessages((prev) => [...prev, {
        id: Date.now().toString(),
        role: "assistant",
        content: "Sorry, I'm having trouble responding. Please try again.",
        timestamp: new Date().toISOString(),
      }])
    } finally {
      setLoading(false)
    }
  }

  // Search syllabus for relevant content
  const searchSyllabus = async (query: string) => {
    try {
      const res = await fetch("/api/tutor/search/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          query,
          program: initialProgram,
          subject: initialSubject,
          topic: initialTopic,
          limit: 3,
        }),
      })
      const data = await res.json()
      return data.results || []
    } catch (error) {
      console.error("Syllabus search error:", error)
      return []
    }
  }

  // Handle Ctrl+Enter to send
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && e.ctrlKey) {
      handleSend(e)
    }
  }

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!initialProgram && !studentId) {
    return <div className="center">
      <Alert title="Configure Tutor">
        <p>
          Select your degree program to enable syllabus-grounded tutoring, or
          <Button onClick={() => window.location.href="/login"}>login</Button>
          to save chat history.
        </p>
      </Alert>
    </div>
  }

  return (
    <div className="ai-tutor-page">
      <header className="ai-tutor-header">
        <Card.Header>
          <Typography.Title3>
            <Globe size="16" /> NSCT AI Tutor
          </Typography.Title3>
        </Card.Header>
        <Card.Meta>
          <Typography.Paragraph>
            <Small>Powered by AI • Syllabus-grounded</Small>
          </Typography.Paragraph>
        </Card.Meta>
      </header>

      <main className="ai-tutor-main">
        {/* Chat history area */}
        <Card className="chat-card">
          <Card.Body>
            {messages.length === 0 && !loading ? (
              <EmptyState
                icon={<Globe size="80" />
                title="Start a conversation"
                description="I'm ready to help you with your NSCT syllabus. Select your degree program above or login to save your chat history."
              />
            ) : (
              <div className="messages-container">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`message ${msg.role}-message`}
                  >
                    <Avatar
                      avatars={msg.role === "assistant" ? [{ avatar: msg.content.substring(0, 1) }] : []}
                    />
                    <div className="message-content">
                      <Typography.Text>{msg.content}</Typography.Text>
                      <Typography.Secondary small>
                        {new Date(msg.timestamp).toLocaleTimeString()}
                      </Typography.Secondary>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card.Header>
        </Card>

        {/* Send message form */}
        <Card className="send-card">
          <Card.Header>
            <Typography.Title4>Ask Your AI Tutor</Typography.Title4>
          </Card.Header>
          <Card.Body>
            <Form onSubmit={handleSend}>
              <Row>
                <Col span={12}>
                  <Input.Group
                    addonAfter={<Button type="primary" htmlType="submit" disabled={loading}>
                      <Loader2 className="small-icon" /> Send
                    </Button>}
                    inputRef={inputRef}
                    placeholder="Type your question about NSCT syllabus..."
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    disabled={loading}
                  />
                </Col>
                <Col span={12}>
                  <Button type="primary" htmlType="submit" disabled={loading}>
                    <MessageCircle className="small-icon" /> Send
                  </Button>
                </Col>
              </Row>
            </Form>
          </Card.Header>
        </Card>
      </main>

      {/* Source references panel (collapsed by default) */}
      {showSearchResults && messages.length > 0 && (
        <Card className="references-card">
          <Card.Header>
            <Typography.Title3>Source References</Typography.Title3>
          </Card.Header>
          <Typography.Paragraph>
            Based on your syllabus, here are relevant concepts:
          </Typography.Paragraph>
          <List.Item
            dataSource={searchResults.map((r: any) => ({
              title: r.content_title || "Unknown",
              description: `${r.similarity.toFixed(1)}% match - ${r.content_text?.substring(0, 100) || ""}...`
            }))}
            renderItem={(item, index) => (
              <List.ItemMeta>
                <List.ItemTitle>{item.title}</List.ItemTitle>
                <List.ItemDescription>{item.description}</List.ItemDescription>
              </List.ItemMeta>
            )}
          />
        </Card>
      )}
    </div>
  )
}

export default AITutor