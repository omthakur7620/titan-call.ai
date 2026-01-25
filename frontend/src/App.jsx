import { useState, useEffect } from 'react'
import { Phone, Activity, Users, History as HistoryIcon, Settings } from 'lucide-react'
import { useStats, useCall } from './hooks/useAPI'
import useWebSocket from './hooks/useWebSocket'
import api from './utils/api'
import PhoneInput from './components/PhoneInput'
import IncomingCall from './components/IncomingCall'
import CallInterface from './components/CallInterface'
import CallSummary from './components/CallSummary'
import StatusSelector from './components/StatusSelector'

function App() {
  // State management
  const [callState, setCallState] = useState('idle') // idle, input, ringing, active, ended
  const [showPhoneInput, setShowPhoneInput] = useState(false)
  const [showSummary, setShowSummary] = useState(false)
  const [showStatusSelector, setShowStatusSelector] = useState(false)
  const [callSummary, setCallSummary] = useState(null)
  const [incomingCallData, setIncomingCallData] = useState(null)
  const [isAISpeaking, setIsAISpeaking] = useState(false)

  // API hooks
  const { stats, fetchStats } = useStats()
  const { currentCall, conversation, startCall, sendMessage, endCall } = useCall()
  
  // WebSocket for real-time updates
  const { isConnected, on } = useWebSocket()

  // Fetch stats on mount
  useEffect(() => {
    fetchStats()
    const interval = setInterval(fetchStats, 30000) // Refresh every 30s
    return () => clearInterval(interval)
  }, [fetchStats])

  // WebSocket event handlers
  useEffect(() => {
    // Listen for call started event
    on('call_started', (data) => {
      console.log('Call started event:', data)
      setIncomingCallData(data)
      setCallState('ringing')
    })

    // Listen for message exchange
    on('message_exchange', (data) => {
      console.log('Message exchange:', data)
      // Simulate AI speaking
      setIsAISpeaking(true)
      setTimeout(() => setIsAISpeaking(false), 2000)
    })

    // Listen for call ended
    on('call_ended', (data) => {
      console.log('Call ended:', data)
      if (data.summary) {
        setCallSummary(data.summary)
        setShowSummary(true)
      }
    })

    // Listen for status updates
    on('status_update', (data) => {
      console.log('Status updated:', data)
      fetchStats()
    })
  }, [on, fetchStats])

  // Handle simulate call click
  const handleSimulateCall = () => {
    setShowPhoneInput(true)
  }

  // Handle phone number submission
  const handlePhoneSubmit = async (phoneNumber) => {
    try {
      setShowPhoneInput(false)
      setCallState('ringing')
      
      // Start call via API
      const callData = await startCall(phoneNumber)
      
      setIncomingCallData({
        phone_number: phoneNumber,
        caller_name: callData.caller_info?.name || 'Unknown',
        is_known: callData.is_known,
        caller_info: callData.caller_info,
        greeting: callData.greeting
      })
    } catch (error) {
      console.error('Failed to start call:', error)
      setCallState('idle')
    }
  }

  // Handle accept call
  const handleAcceptCall = () => {
    setCallState('active')
  }

  // Handle reject call
  const handleRejectCall = () => {
    setCallState('idle')
    setIncomingCallData(null)
  }

  // Handle send message in active call
  const handleSendMessage = async (message) => {
    try {
      setIsAISpeaking(true)
      await sendMessage(message)
      
      // Simulate AI speaking duration
      setTimeout(() => {
        setIsAISpeaking(false)
      }, 2000)
    } catch (error) {
      console.error('Failed to send message:', error)
      setIsAISpeaking(false)
    }
  }

  // Handle end call
  const handleEndCall = async () => {
    try {
      const summary = await endCall()
      setCallSummary(summary)
      setShowSummary(true)
      setCallState('idle')
      setIncomingCallData(null)
      fetchStats() // Refresh stats after call
    } catch (error) {
      console.error('Failed to end call:', error)
      setCallState('idle')
    }
  }

  // Handle close summary
  const handleCloseSummary = () => {
    setShowSummary(false)
    setCallSummary(null)
  }

  // Handle status change
  const handleStatusChange = async (newStatus) => {
    try {
      await api.updateStatus(newStatus)
      fetchStats() // Refresh stats to show new status
      return true
    } catch (error) {
      console.error('Failed to update status:', error)
      throw error
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-8">
      <div className="flex gap-8 max-w-7xl w-full">
        
        {/* Main Phone Screen */}
        <div className="flex-1 flex flex-col items-center">
          <div className="bg-white rounded-[40px] phone-shadow overflow-hidden relative"
               style={{ width: '375px', height: '812px' }}>
            
            {/* iPhone Notch */}
            <div className="phone-notch"></div>
            
            {/* Status Bar */}
            <div className="absolute top-0 left-0 right-0 h-11 flex items-center justify-between px-8 pt-2 text-xs font-medium z-50">
              <span>9:41</span>
              <div className="flex items-center gap-1">
                <Activity size={14} />
                <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}></div>
                <div className="w-5 h-3 border border-black rounded-sm">
                  <div className="w-3 h-full bg-black"></div>
                </div>
              </div>
            </div>

            {/* Main Content Area */}
            <div className="h-full pt-14 pb-8 px-6 flex flex-col relative">
              
              {/* IDLE STATE */}
              {callState === 'idle' && (
                <>
                  {/* Header */}
                  <div className="text-center mb-8">
                    <h1 className="text-2xl font-bold text-gradient mb-2">TITAN AI</h1>
                    <p className="text-gray-600 text-sm">Om's Personal Assistant</p>
                  </div>

                  {/* Status Display - Click to change */}
                  <div className="flex justify-center mb-6">
                    <button
                      onClick={() => setShowStatusSelector(true)}
                      className={`status-badge ${stats.currentStatus.toLowerCase().replace('_', '-')} cursor-pointer hover:shadow-lg transition-all`}
                    >
                      <div className="w-2 h-2 rounded-full bg-current animate-pulse"></div>
                      {stats.currentStatus.replace('_', ' ')}
                      <span className="text-xs ml-2">▼</span>
                    </button>
                  </div>

                  {/* Main Interface */}
                  <div className="flex-1 flex flex-col items-center justify-center">
                    <div className="text-center space-y-8">
                      <div className="w-32 h-32 mx-auto rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                        <Phone size={48} className="text-white" />
                      </div>
                      
                      <div>
                        <h2 className="text-xl font-semibold mb-2">Ready to Assist</h2>
                        <p className="text-gray-500 text-sm">Waiting for incoming call...</p>
                      </div>

                      <button
                        onClick={handleSimulateCall}
                        className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-full font-semibold hover:shadow-lg transform hover:scale-105 transition-all"
                      >
                        Simulate Call
                      </button>
                    </div>
                  </div>

                  {/* Bottom Navigation */}
                  <div className="flex justify-around py-4 border-t border-gray-200 mt-4">
                    <button className="flex flex-col items-center gap-1 text-purple-600">
                      <Phone size={20} />
                      <span className="text-xs">Calls</span>
                    </button>
                    <button className="flex flex-col items-center gap-1 text-gray-600 hover:text-purple-600 transition-colors">
                      <Users size={20} />
                      <span className="text-xs">Contacts</span>
                    </button>
                    <button className="flex flex-col items-center gap-1 text-gray-600 hover:text-purple-600 transition-colors">
                      <HistoryIcon size={20} />
                      <span className="text-xs">History</span>
                    </button>
                    <button className="flex flex-col items-center gap-1 text-gray-600 hover:text-purple-600 transition-colors">
                      <Settings size={20} />
                      <span className="text-xs">Settings</span>
                    </button>
                  </div>
                </>
              )}

              {/* RINGING STATE */}
              {callState === 'ringing' && incomingCallData && (
                <IncomingCall
                  callerName={incomingCallData.caller_name}
                  phoneNumber={incomingCallData.phone_number}
                  isKnown={incomingCallData.is_known}
                  onAccept={handleAcceptCall}
                  onReject={handleRejectCall}
                />
              )}

              {/* ACTIVE CALL STATE */}
              {callState === 'active' && currentCall && (
                <CallInterface
                  callerName={currentCall.callerName}
                  callerInfo={currentCall.callerInfo}
                  conversation={conversation}
                  isAISpeaking={isAISpeaking}
                  onSendMessage={handleSendMessage}
                  onEndCall={handleEndCall}
                />
              )}

            </div>
          </div>
        </div>

        {/* Dashboard Sidebar */}
        <div className="w-80 space-y-6">
          
          {/* Stats Card */}
          <div className="bg-white rounded-2xl p-6 shadow-card">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <Activity size={20} className="text-purple-600" />
              Dashboard
            </h3>
            
            <div className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-600">Total Calls</span>
                <span className="font-bold text-2xl text-purple-600">{stats.totalCalls}</span>
              </div>
              
              <div className="flex items-center justify-between p-3 bg-gray-50 rounded-xl">
                <span className="text-gray-600">Known Contacts</span>
                <span className="font-bold text-2xl text-blue-600">{stats.totalCallers}</span>
              </div>

              <div className="p-3 bg-gradient-to-r from-blue-50 to-purple-50 rounded-xl">
                <p className="text-xs text-gray-600 mb-1">Current Status</p>
                <p className="font-semibold text-purple-700">{stats.currentStatus.replace('_', ' ')}</p>
              </div>

              <div className="p-3 bg-green-50 rounded-xl border border-green-200">
                <p className="text-xs text-gray-600 mb-1">WebSocket</p>
                <p className={`font-semibold ${isConnected ? 'text-green-600' : 'text-red-600'}`}>
                  {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
                </p>
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="bg-white rounded-2xl p-6 shadow-card">
            <h3 className="font-semibold mb-4">Quick Actions</h3>
            
            <div className="space-y-2">
              <button 
                onClick={handleSimulateCall}
                className="w-full py-3 px-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-xl hover:shadow-lg transition-all text-left"
              >
                📞 Start New Call
              </button>
              <button 
                onClick={() => setShowStatusSelector(true)}
                className="w-full py-3 px-4 bg-gray-100 text-gray-700 rounded-xl hover:bg-gray-200 transition-all text-left"
              >
                🔄 Change Status
              </button>
              <button className="w-full py-3 px-4 bg-gray-100 text-gray-700 rounded-xl hover:bg-gray-200 transition-all text-left">
                👥 View All Contacts
              </button>
              <button className="w-full py-3 px-4 bg-gray-100 text-gray-700 rounded-xl hover:bg-gray-200 transition-all text-left">
                📋 Call History
              </button>
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-2xl p-6 shadow-card">
            <h3 className="font-semibold mb-4">Recent Calls</h3>
            
            <div className="space-y-3">
              <div className="flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg transition-colors cursor-pointer">
                <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                  <span className="font-semibold text-purple-700">K</span>
                </div>
                <div className="flex-1">
                  <p className="font-medium text-sm">Krishna</p>
                  <p className="text-xs text-gray-500">2 mins ago</p>
                </div>
                <div className="urgency-low text-xs px-2 py-1 rounded-full">
                  LOW
                </div>
              </div>

              <div className="flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg transition-colors cursor-pointer">
                <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                  <span className="font-semibold text-blue-700">R</span>
                </div>
                <div className="flex-1">
                  <p className="font-medium text-sm">Rajesh</p>
                  <p className="text-xs text-gray-500">1 hour ago</p>
                </div>
                <div className="urgency-high text-xs px-2 py-1 rounded-full">
                  HIGH
                </div>
              </div>
            </div>
          </div>

        </div>

      </div>

      {/* Modals */}
      <PhoneInput
        isOpen={showPhoneInput}
        onClose={() => setShowPhoneInput(false)}
        onSubmit={handlePhoneSubmit}
      />

      <CallSummary
        summary={callSummary}
        isOpen={showSummary}
        onClose={handleCloseSummary}
      />

      <StatusSelector
        isOpen={showStatusSelector}
        currentStatus={stats.currentStatus}
        onClose={() => setShowStatusSelector(false)}
        onStatusChange={handleStatusChange}
      />

    </div>
  )
}

export default App