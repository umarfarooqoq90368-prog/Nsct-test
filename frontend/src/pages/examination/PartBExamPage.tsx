import React, { useEffect, useState } from "react"
import { Button, Card, Row, Col, Form } from "react-bootstrap"

interface PromptScenario {
  id: string
  title: string
  description: string
  scenario_name: string
  prompt_instructions: string
  estimated_time_minutes: number
}

interface PartBExamState {
  exam_id: number
  exam_token: string
  scenario: PromptScenario | null
  prompt_text: string
  word_count: number
  time_remaining_seconds: number
  is_submitted: boolean
  is_expired: boolean
}

const PartBExamPage: React.FC = () => {
  const [examState, setExamState] = useState<PartBExamState | null>(null)
  const [loading, setLoading] = useState(true)
  const [showResults, setShowResults] = useState(false)

  // Mock scenarios
  const scenarios: PromptScenario[] = [
    {
      id: "smart_healthcare",
      title: "Smart Healthcare Management",
      description: "Manage smart healthcare systems",
      scenario_name: "smart_healthcare",
      prompt_instructions: "",
      estimated_time_minutes: 30,
    },
    {
      id: "flood_prediction",
      title: "Flood Prediction and Alert System",
      description: "Predict and alert for flooding",
      scenario_name: "flood_prediction",
      prompt_instructions: "",
      estimated_time_minutes: 30,
    },
  ]

  useEffect(() => {
    // Simulate fetching examination state
    const mockExamState: PartBExamState = {
      exam_id: 1,
      exam_token: "mock-token",
      scenario: scenarios[0],
      prompt_text: "Analyze the following case study...",
      word_count: 0,
      time_remaining_seconds: 1800,
      is_submitted: false,
      is_expired: false,
    }
    setExamState(mockExamState)
    setLoading(false)
  }, [])

  if (loading) {
    return (
      <div>
        <h2>Part B Examination</h2>
        <p>Loading examination...</p>
      </div>
    )
  }

  if (!examState || !examState.scenario) {
    return (
      <div>
        <h2>Part B Examination</h2>
        <p>No examination scenario selected.</p>
      </div>
    )
  }

  const { scenario } = examState

  return (
    <div>
      <h2>Part B: {scenario.title}</h2>
      <Card>
        <Card.Header>{scenario.title}</Card.Header>
        <Card.Body>
          <p>{scenario.description}</p>
          <p>Estimated time: {scenario.estimated_time_minutes} minutes</p>
          <Form>
            <Form.Group controlId="promptText">
              <Form.Label>Prompt Text</Form.Label>
              <Form.Control
                as="textarea"
                rows={8}
                disabled
                value={examState.prompt_text}
              />
            </Form.Group>
            <Form.Group controlId="wordCount">
              <Form.Label>Word Count</Form.Label>
              <Form.Control type="number" value={examState.word_count} disabled />
            </Form.Group>
          </Form>
        </Card.Body>
        <Card.Footer>
          <div className="d-flex justify-content-between">
            <span>Time remaining: {examState.time_remaining_seconds} seconds</span>
            <Button variant="primary">Submit</Button>
          </div>
        </Card.Footer>
      </Card>
    </div>
  )
}

export default PartBExamPage