import React from "react"

const ForgotPasswordPage: React.FC = () => {
  return (
    <div>
      <h2>Forgot Password</h2>
      <form>
        <div>
          <label htmlFor="email">Email</label>
          <input type="email" id="email" placeholder="Email" />
        </div>
        <button type="submit" className="btn btn-primary">Send Reset Link</button>
      </form>
    </div>
  )
}
export default ForgotPasswordPage