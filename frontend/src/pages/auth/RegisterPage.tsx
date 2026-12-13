import React from "react"

const RegisterPage: React.FC = () => {
  return (
    <div>
      <h2>Register</h2>
      <form>
        <div>
          <label htmlFor="username">Username</label>
          <input type="text" id="username" placeholder="Username" />
        </div>
        <div>
          <label htmlFor="password">Password</label>
          <input type="password" id="password" placeholder="Password" />
        </div>
        <button type="submit" className="btn btn-primary">Create Account</button>
      </form>
    </div>
  )
}
export default RegisterPage