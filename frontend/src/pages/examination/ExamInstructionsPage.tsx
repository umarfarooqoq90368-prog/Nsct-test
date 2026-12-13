import React from "react"
import { Button, Card } from "react-bootstrap"

interface ExamInstructionsProps {
  onStart: () => void
  examTitle: string
  duration: number
}

const ExamInstructionsPage: React.FC<ExamInstructionsProps> = ({ onStart, examTitle, duration }) => {
  return (
    <div>
      <h2>Exam Instructions</h2>
      <Card>
        <Card.Header>{examTitle}</Card.Header>
        <Card.Body>
          <p>This examination will test your knowledge of the NSCT syllabus.</p>
          <p>Duration: {duration} minutes</p>
          <p>You will be asked a series of questions. Read each question carefully and select the best answer.</p>
          <p>You can mark questions for review and return to them later.</p>
        </Card.Body>
      </Card>
      <div className="mt-4">
        <Button onClick={onStart} variant="primary">Start Examination</Button>
      </div>
    </div>
  )
}

export default ExamInstructionsPage