/**
 * Titan AI - API Client
 * Handles all communication with FastAPI backend
 */

const API_BASE_URL = 'http://localhost:8000'

class TitanAPI {
  /**
   * Get system statistics
   */
  async getStats() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/stats`)
      return await response.json()
    } catch (error) {
      console.error('Failed to fetch stats:', error)
      throw error
    }
  }

  /**
   * Get Om's current status
   */
  async getStatus() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/status`)
      return await response.json()
    } catch (error) {
      console.error('Failed to fetch status:', error)
      throw error
    }
  }

  /**
   * Update Om's status
   */
  async updateStatus(status) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/status`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status }),
      })
      return await response.json()
    } catch (error) {
      console.error('Failed to update status:', error)
      throw error
    }
  }

  /**
   * Get all known callers
   */
  async getCallers() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/callers`)
      return await response.json()
    } catch (error) {
      console.error('Failed to fetch callers:', error)
      throw error
    }
  }

  /**
   * Get specific caller info
   */
  async getCallerInfo(phoneNumber) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/callers/${encodeURIComponent(phoneNumber)}`)
      return await response.json()
    } catch (error) {
      console.error('Failed to fetch caller info:', error)
      throw error
    }
  }

  /**
   * Get call history
   */
  async getCallHistory() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/history`)
      return await response.json()
    } catch (error) {
      console.error('Failed to fetch call history:', error)
      throw error
    }
  }

  /**
   * Start a new call
   */
  async startCall(phoneNumber) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/call/start`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ phone_number: phoneNumber }),
      })
      return await response.json()
    } catch (error) {
      console.error('Failed to start call:', error)
      throw error
    }
  }

  /**
   * Send message in active call
   */
  async sendMessage(phoneNumber, message) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/call/message`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          phone_number: phoneNumber,
          message: message,
        }),
      })
      return await response.json()
    } catch (error) {
      console.error('Failed to send message:', error)
      throw error
    }
  }

  /**
   * End call and get summary
   */
  async endCall(phoneNumber) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/call/end`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ phone_number: phoneNumber }),
      })
      return await response.json()
    } catch (error) {
      console.error('Failed to end call:', error)
      throw error
    }
  }
}

// Export singleton instance
export const api = new TitanAPI()
export default api