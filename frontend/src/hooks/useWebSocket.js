/**
 * Titan AI - WebSocket Hook
 * Real-time communication with backend
 */

import { useState, useEffect, useCallback, useRef } from 'react'

const WS_URL = 'ws://localhost:8000/ws'

export const useWebSocket = () => {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState(null)
  const [connectionError, setConnectionError] = useState(null)
  
  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const reconnectAttemptsRef = useRef(0)
  const maxReconnectAttempts = 5

  // Event handlers storage
  const eventHandlersRef = useRef({})

  /**
   * Connect to WebSocket
   */
  const connect = useCallback(() => {
    try {
      console.log('🔌 Connecting to WebSocket...')
      
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws

      ws.onopen = () => {
        console.log('✅ WebSocket connected')
        setIsConnected(true)
        setConnectionError(null)
        reconnectAttemptsRef.current = 0
      }

      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          console.log('📨 WebSocket message:', message)
          
          setLastMessage(message)

          // Call registered event handlers
          const { type, data } = message
          if (type && eventHandlersRef.current[type]) {
            eventHandlersRef.current[type](data)
          }
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error)
        }
      }

      ws.onerror = (error) => {
        console.error('❌ WebSocket error:', error)
        setConnectionError('Connection error')
      }

      ws.onclose = () => {
        console.log('🔌 WebSocket disconnected')
        setIsConnected(false)

        // Attempt to reconnect
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current += 1
          const delay = Math.min(1000 * Math.pow(2, reconnectAttemptsRef.current), 10000)
          
          console.log(`🔄 Reconnecting in ${delay}ms (attempt ${reconnectAttemptsRef.current}/${maxReconnectAttempts})`)
          
          reconnectTimeoutRef.current = setTimeout(() => {
            connect()
          }, delay)
        } else {
          setConnectionError('Max reconnection attempts reached')
        }
      }
    } catch (error) {
      console.error('Failed to create WebSocket:', error)
      setConnectionError(error.message)
    }
  }, [])

  /**
   * Disconnect from WebSocket
   */
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
    }
    
    if (wsRef.current) {
      wsRef.current.close()
      wsRef.current = null
    }
    
    setIsConnected(false)
  }, [])

  /**
   * Send message to WebSocket
   */
  const sendMessage = useCallback((message) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
      console.log('📤 Sent WebSocket message:', message)
    } else {
      console.warn('⚠️ WebSocket not connected')
    }
  }, [])

  /**
   * Register event handler for specific message type
   */
  const on = useCallback((eventType, handler) => {
    eventHandlersRef.current[eventType] = handler
    console.log(`📝 Registered handler for: ${eventType}`)
  }, [])

  /**
   * Unregister event handler
   */
  const off = useCallback((eventType) => {
    delete eventHandlersRef.current[eventType]
    console.log(`🗑️ Unregistered handler for: ${eventType}`)
  }, [])

  // Connect on mount, disconnect on unmount
  useEffect(() => {
    connect()

    return () => {
      disconnect()
    }
  }, [connect, disconnect])

  return {
    isConnected,
    connectionError,
    lastMessage,
    sendMessage,
    on,
    off,
    reconnect: connect,
  }
}

export default useWebSocket