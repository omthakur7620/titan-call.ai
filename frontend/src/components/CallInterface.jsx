/**
 * Call Interface Component - VOICE ENABLED
 * Active call screen with real voice input/output
 */

import { useState, useRef, useEffect } from 'react'
import { PhoneOff, Mic, MicOff } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import speechAPI from '../utils/speechAPI'

export default function CallInterface({ 
  callerName,
  callerInfo,
  conversation,
  isAISpeaking,
  onSendMessage,
  onEndCall 
}) {
  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [lastTranscript, setLastTranscript] = useState('')
  const [interimText, setInterimText] = useState('') // Show what's being said in real-time
  const [confidence, setConfidence] = useState(0) // Recognition confidence
  const conversationEndRef = useRef(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    conversationEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [conversation])

  // Auto-speak AI responses
  useEffect(() => {
    const lastMessage = conversation[conversation.length - 1]
    
    if (lastMessage && lastMessage.role === 'ai') {
      // Speak the AI's message
      handleAISpeak(lastMessage.message)
    }
  }, [conversation])

  // Handle AI speaking
  const handleAISpeak = async (text) => {
    try {
      setIsSpeaking(true)
      
      await speechAPI.speak(
        text,
        () => console.log('AI started speaking'),
        () => {
          console.log('AI finished speaking')
          setIsSpeaking(false)
          // Auto-start listening for caller response
          setTimeout(() => handleListen(), 500)
        },
        (error) => {
          console.error('Speech error:', error)
          setIsSpeaking(false)
        }
      )
    } catch (error) {
      console.error('Failed to speak:', error)
      setIsSpeaking(false)
    }
  }

  // Handle listening for caller
  const handleListen = async () => {
    if (isListening || isSpeaking) return

    try {
      setIsListening(true)
      setInterimText('')
      
      const transcript = await speechAPI.listen(
        (text, conf) => {
          console.log(`✅ Final: "${text}" (${(conf * 100).toFixed(0)}% confidence)`)
          setLastTranscript(text)
          setConfidence(conf)
          setInterimText('')
        },
        (error) => {
          console.error('Listen error:', error)
          setIsListening(false)
          setInterimText('')
        },
        () => {
          console.log('🎤 Started listening...')
        },
        () => {
          console.log('🛑 Stopped listening')
        },
        (interim, isFinal) => {
          // Show interim results in real-time
          if (!isFinal) {
            console.log(`⏳ Interim: "${interim}"`)
            setInterimText(interim)
          }
        }
      )

      setIsListening(false)
      setInterimText('')
      
      // Send the transcript to backend
      if (transcript && transcript.trim()) {
        await onSendMessage(transcript)
      }
      
    } catch (error) {
      console.error('Failed to listen:', error)
      setIsListening(false)
      setInterimText('')
    }
  }

  // Manual stop listening
  const handleStopListening = () => {
    speechAPI.stopListening()
    setIsListening(false)
  }

  return (
    <div className="absolute inset-0 flex flex-col bg-gradient-to-b from-gray-50 to-white">
      
      {/* Header - Caller Info */}
      <div className="p-6 bg-white border-b border-gray-200">
        <div className="flex items-center gap-4">
          {/* Avatar */}
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ duration: 0.3 }}
            className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg"
          >
            <span className="text-2xl font-bold text-white">
              {callerName.charAt(0).toUpperCase()}
            </span>
          </motion.div>

          {/* Caller Details */}
          <div className="flex-1">
            <h3 className="font-semibold text-lg">{callerName}</h3>
            {callerInfo?.relationship && (
              <p className="text-sm text-gray-500 capitalize">
                {callerInfo.relationship.replace('_', ' ')}
              </p>
            )}
            {callerInfo?.company && (
              <p className="text-xs text-gray-400">{callerInfo.company}</p>
            )}
          </div>

          {/* Voice Status */}
          <div className="text-right">
            {isSpeaking && (
              <div className="flex items-center gap-2 text-purple-600">
                <div className="speaking-wave">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
                <span className="text-xs font-medium">AI Speaking</span>
              </div>
            )}
            {isListening && (
              <div className="flex flex-col items-end">
                <div className="flex items-center gap-2 text-green-600 mb-1">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                  <span className="text-xs font-medium">Listening...</span>
                </div>
                {interimText && (
                  <div className="text-xs text-gray-500 italic max-w-[200px] text-right">
                    "{interimText}..."
                  </div>
                )}
              </div>
            )}
            {!isSpeaking && !isListening && (
              <div className="flex items-center gap-2 text-gray-400">
                <div className="w-2 h-2 bg-gray-400 rounded-full"></div>
                <span className="text-xs font-medium">Ready</span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Conversation Area */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4 conversation-scroll">
        <AnimatePresence>
          {conversation.map((msg, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.3 }}
              className={`flex ${msg.role === 'ai' ? 'justify-start' : 'justify-end'}`}
            >
              <div className={`message-bubble ${msg.role}`}>
                <p className="text-sm leading-relaxed">{msg.message}</p>
                <span className="text-xs opacity-60 mt-1 block">
                  {new Date(msg.timestamp).toLocaleTimeString('en-US', { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </span>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        <div ref={conversationEndRef} />
      </div>

      {/* Voice Controls */}
      <div className="p-6 bg-white border-t border-gray-200">
        
        {/* Large Microphone Button */}
        <div className="flex flex-col items-center gap-4 mb-6">
          <button
            onClick={isListening ? handleStopListening : handleListen}
            disabled={isSpeaking}
            className={`w-20 h-20 rounded-full flex items-center justify-center transition-all ${
              isListening 
                ? 'bg-red-500 hover:bg-red-600 animate-pulse' 
                : isSpeaking
                ? 'bg-gray-300 cursor-not-allowed'
                : 'bg-gradient-to-r from-blue-500 to-purple-600 hover:shadow-xl'
            }`}
          >
            {isListening ? (
              <MicOff className="text-white" size={32} />
            ) : (
              <Mic className="text-white" size={32} />
            )}
          </button>
          
          <div className="text-center">
            {isSpeaking && (
              <p className="text-sm font-medium text-purple-600">AI is speaking...</p>
            )}
            {isListening && (
              <>
                <p className="text-sm font-medium text-green-600">Listening for your voice...</p>
                {confidence > 0 && (
                  <p className="text-xs text-gray-400 mt-1">
                    Confidence: {(confidence * 100).toFixed(0)}%
                  </p>
                )}
              </>
            )}
            {!isSpeaking && !isListening && (
              <p className="text-sm text-gray-500">Tap microphone to speak</p>
            )}
            {lastTranscript && !isListening && (
              <p className="text-xs text-gray-400 mt-2 max-w-[250px] truncate">
                Last: "{lastTranscript}"
              </p>
            )}
          </div>
        </div>

        {/* End Call Button */}
        <button
          onClick={onEndCall}
          className="w-full py-4 bg-red-500 text-white rounded-2xl font-semibold hover:bg-red-600 transition-all flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
        >
          <PhoneOff size={20} />
          End Call
        </button>
      </div>

    </div>
  )
}