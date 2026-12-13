import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState, useEffect, useRef } from "react";
import { Button, Card, Col, Row, Typography, Input, Form, Alert, Avatar, MessageCircle, EmptyState, } from "antd";
import { useQueryClient } from "@tanstack/react-query";
import { Globe, Loader2 } from "lucide-react";
import "./AITutor.css";
const AITutor = ({ studentId, initialProgram, initialSubject, initialTopic }) => {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const [showSearchResults, setShowSearchResults] = useState(false);
    const queryClient = useQueryClient();
    const inputRef = useRef(null);
    // Initialize with a system message about the NSCT AI Tutor
    useEffect(() => {
        if (messages.length === 0) {
            setMessages([
                {
                    id: "1",
                    role: "assistant",
                    content: "Hello! I'm your NSCT AI Tutor. I can help you study syllabus topics, explain concepts, answer questions about your courses, and generate practice questions. I'm grounded in your specific degree program syllabus.\n\nHow can I help you today?",
                    timestamp: new Date().toISOString(),
                },
            ]);
        }
    }, [messages.length]);
    // Load chat history for the student
    useEffect(() => {
        const loadChatHistory = async () => {
            if (!studentId)
                return;
            try {
                const res = await fetch(`/api/chat/sessions/?student_id=${studentId}`);
                const data = await res.json();
                if (data && data.sessions) {
                    // Set up messages from the most recent session
                    const latestSession = data.sessions[0];
                    if (latestSession.messages && latestSession.messages.length > 0) {
                        setMessages(latestSession.messages.map((msg) => ({
                            id: msg.id,
                            role: msg.message_type === "user" ? "user" : "assistant",
                            content: msg.content,
                            timestamp: msg.created_at,
                            metadata: msg.metadata,
                        })));
                    }
                }
            }
            catch (error) {
                console.error("Failed to load chat history:", error);
            }
        };
        loadChatHistory();
    }, [studentId]);
    // Send message to the AI Tutor
    const handleSend = async (e) => {
        e.preventDefault();
        const trimmedInput = input.trim();
        if (!trimmedInput)
            return;
        setLoading(true);
        // Add user message to state immediately
        setMessages((prev) => [...prev, {
                id: Date.now().toString(),
                role: "user",
                content: trimmedInput,
                timestamp: new Date().toISOString(),
            }]);
        setInput("");
        inputRef.current?.focus();
        try {
            // Search for relevant syllabus content first
            const searchResults = await searchSyllabus(trimmedInput);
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
            });
            const data = await res.json();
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
                    }]);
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
                            ]).map((m) => ({
                                id: m.id,
                                message_type: m.role,
                                content: m.content,
                                metadata: m.metadata,
                            })),
                        }),
                    });
                }
            }
            else {
                // Show error
                setMessages((prev) => [...prev, {
                        id: Date.now().toString(),
                        role: "assistant",
                        content: `Error: ${data.error || "Unknown error occurred"}`,
                        timestamp: new Date().toISOString(),
                    }]);
            }
        }
        catch (error) {
            console.error("AI Tutor error:", error);
            setMessages((prev) => [...prev, {
                    id: Date.now().toString(),
                    role: "assistant",
                    content: "Sorry, I'm having trouble responding. Please try again.",
                    timestamp: new Date().toISOString(),
                }]);
        }
        finally {
            setLoading(false);
        }
    };
    // Search syllabus for relevant content
    const searchSyllabus = async (query) => {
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
            });
            const data = await res.json();
            return data.results || [];
        }
        catch (error) {
            console.error("Syllabus search error:", error);
            return [];
        }
    };
    // Handle Ctrl+Enter to send
    const handleKeyDown = (e) => {
        if (e.key === "Enter" && e.ctrlKey) {
            handleSend(e);
        }
    };
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!initialProgram && !studentId) {
        return _jsx("div", { className: "center", children: _jsx(Alert, { title: "Configure Tutor", children: _jsxs("p", { children: ["Select your degree program to enable syllabus-grounded tutoring, or", _jsx(Button, { onClick: () => window.location.href = "/login", children: "login" }), "to save chat history."] }) }) });
    }
    return (_jsxs("div", { className: "ai-tutor-page", children: [_jsxs("header", { className: "ai-tutor-header", children: [_jsx(Card.Header, { children: _jsxs(Typography.Title3, { children: [_jsx(Globe, { size: "16" }), " NSCT AI Tutor"] }) }), _jsx(Card.Meta, { children: _jsx(Typography.Paragraph, { children: _jsx(Small, { children: "Powered by AI \u2022 Syllabus-grounded" }) }) })] }), _jsxs("main", { className: "ai-tutor-main", children: [_jsx(Card, { className: "chat-card", children: _jsx(Card.Body, { children: messages.length === 0 && !loading ? (_jsx(EmptyState, { title: "Start a conversation", icon: _jsx(Globe, { size: "80" }) })) : (_jsx("div", { className: "messages-container", children: messages.map((msg) => (_jsxs("div", { className: `message ${msg.role}-message`, children: [_jsx(Avatar, { avatars: msg.role === "assistant" ? [{ avatar: msg.content.substring(0, 1) }] : [] }), _jsxs("div", { className: "message-content", children: [_jsx(Typography.Text, { children: msg.content }), _jsx(Typography.Secondary, { small: true, children: new Date(msg.timestamp).toLocaleTimeString() })] })] }, msg.id))) })) }) }), _jsxs(Card, { className: "send-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title4, { children: "Ask Your AI Tutor" }) }), _jsx(Card.Body, { children: _jsx(Form, { onSubmit: handleSend, children: _jsxs(Row, { children: [_jsx(Col, { span: 12, children: _jsx(Input.Group, { addonAfter: _jsxs(Button, { type: "primary", htmlType: "submit", disabled: loading, children: [_jsx(Loader2, { className: "small-icon" }), " Send"] }), inputRef: inputRef, placeholder: "Type your question about NSCT syllabus...", value: input, onChange: (e) => setInput(e.target.value), onKeyDown: handleKeyDown, disabled: loading }) }), _jsx(Col, { span: 12, children: _jsxs(Button, { type: "primary", htmlType: "submit", disabled: loading, children: [_jsx(MessageCircle, { className: "small-icon" }), " Send"] }) })] }) }) })] })] }), showSearchResults && messages.length > 0 && (_jsxs(Card, { className: "references-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Source References" }) }), _jsx(Typography.Paragraph, { children: "Based on your syllabus, here are relevant concepts:" }), _jsx(List.Item, { dataSource: searchResults.map((r) => ({
                            title: r.content_title || "Unknown",
                            description: `${r.similarity.toFixed(1)}% match - ${r.content_text?.substring(0, 100) || ""}...`
                        })), renderItem: (item, index) => (_jsxs(List.ItemMeta, { children: [_jsx(List.ItemTitle, { children: item.title }), _jsx(List.ItemDescription, { children: item.description })] })) })] }))] }));
};
export default AITutor;
