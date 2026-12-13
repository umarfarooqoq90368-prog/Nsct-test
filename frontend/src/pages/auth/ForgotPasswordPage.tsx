import React from "react"
import { Input } from "react-bootstrap"
import { Button } from "react-bootstrap"

const ForgotPasswordPage: React.FC = () => {
  return (
    <div>
      <h2>Forgot Password</h2>
      <Input.Group>
        <Input placeholder="Email" />
        <Button type="primary">Send Reset Link</Button>
      </Input.Group>
    </div>
  )
}
export default ForgotPasswordPage