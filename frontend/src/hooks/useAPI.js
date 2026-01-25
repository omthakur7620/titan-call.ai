/**
 * Titan AI - API Hooks
 * React hooks for API calls with loading and error states
 */

import { useState, useCallback } from 'react'
import api from '../utils/api'

/**
 * Hook for API calls with loading state
 */
export const useAPICall = () => {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const execute = useCallback(async (apiFunction, ...args) => {
    setLoading(true)
    setError(null)
    
    try {
      const result = await apiFunction(...args)
      setLoading(false)
      return result
    } catch (err) {
      setError(err.message || 'An error occurred')
      setLoading(false)
      throw err
    }
  }, [])

  return { execute, loading, error }
}

/**
 * Hook for fetching stats
 */
export const useStats = () => {
  const [stats, setStats] = useState({
    totalCalls: 0,
    totalCallers: 0,
    currentStatus: 'AVAILABLE',
  })
  const { execute, loading, error } = useAPICall()

  const fetchStats = useCallback(async () => {
    try {
      const data = await execute(api.getStats)
      setStats({
        totalCalls: data.total_calls,
        totalCallers: data.total_callers,
        currentStatus: data.current_status,
      })
    } catch (err) {
      console.error('Failed to fetch stats:', err)
    }
  }, [execute])

  return { stats, fetchStats, loading, error }
}

/**
 * Hook for managing status
 */
export const useStatus = () => {
  const [status, setStatus] = useState('AVAILABLE')
  const { execute, loading, error } = useAPICall()

  const updateStatus = useCallback(async (newStatus) => {
    try {
      await execute(api.updateStatus, newStatus)
      setStatus(newStatus)
    } catch (err) {
      console.error('Failed to update status:', err)
      throw err
    }
  }, [execute])

  const fetchStatus = useCallback(async () => {
    try {
      const data = await execute(api.getStatus)
      setStatus(data.status)
    } catch (err) {
      console.error('Failed to fetch status:', err)
    }
  }, [execute])

  return { status, updateStatus, fetchStatus, loading, error }
}

/**
 * Hook for managing calls
 */
export const useCall = () => {
  const [currentCall, setCurrentCall] = useState(null)
  const [conversation, setConversation] = useState([])
  const { execute, loading, error } = useAPICall()

  const startCall = useCallback(async (phoneNumber) => {
    try {
      const data = await execute(api.startCall, phoneNumber)
      setCurrentCall({
        phoneNumber,
        callerName: data.caller_info?.name || 'Unknown',
        isKnown: data.is_known,
        callerInfo: data.caller_info,
      })
      setConversation([{
        role: 'ai',
        message: data.greeting,
        timestamp: new Date().toISOString(),
      }])
      return data
    } catch (err) {
      console.error('Failed to start call:', err)
      throw err
    }
  }, [execute])

  const sendMessage = useCallback(async (message) => {
    if (!currentCall) {
      throw new Error('No active call')
    }

    // Add caller message to conversation
    setConversation(prev => [...prev, {
      role: 'caller',
      message,
      timestamp: new Date().toISOString(),
    }])

    try {
      const data = await execute(api.sendMessage, currentCall.phoneNumber, message)
      
      // Add AI response to conversation
      setConversation(prev => [...prev, {
        role: 'ai',
        message: data.ai_response,
        timestamp: new Date().toISOString(),
      }])

      return data
    } catch (err) {
      console.error('Failed to send message:', err)
      throw err
    }
  }, [currentCall, execute])

  const endCall = useCallback(async () => {
    if (!currentCall) {
      throw new Error('No active call')
    }

    try {
      const data = await execute(api.endCall, currentCall.phoneNumber)
      const summary = data.summary
      
      // Clear call state
      setCurrentCall(null)
      setConversation([])
      
      return summary
    } catch (err) {
      console.error('Failed to end call:', err)
      throw err
    }
  }, [currentCall, execute])

  return {
    currentCall,
    conversation,
    startCall,
    sendMessage,
    endCall,
    loading,
    error,
  }
}

/**
 * Hook for call history
 */
export const useCallHistory = () => {
  const [history, setHistory] = useState([])
  const { execute, loading, error } = useAPICall()

  const fetchHistory = useCallback(async () => {
    try {
      const data = await execute(api.getCallHistory)
      setHistory(data.calls || [])
    } catch (err) {
      console.error('Failed to fetch history:', err)
    }
  }, [execute])

  return { history, fetchHistory, loading, error }
}

/**
 * Hook for callers list
 */
export const useCallers = () => {
  const [callers, setCallers] = useState([])
  const { execute, loading, error } = useAPICall()

  const fetchCallers = useCallback(async () => {
    try {
      const data = await execute(api.getCallers)
      setCallers(data.callers || [])
    } catch (err) {
      console.error('Failed to fetch callers:', err)
    }
  }, [execute])

  return { callers, fetchCallers, loading, error }
}