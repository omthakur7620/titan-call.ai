/**
 * Incoming Call Component
 * Full-screen ringing animation with Accept/Reject
 */

import { Phone, PhoneOff } from 'lucide-react'
import { motion } from 'framer-motion'

export default function IncomingCall({ 
  callerName, 
  phoneNumber, 
  isKnown, 
  onAccept, 
  onReject 
}) {
  return (
    <div className="absolute inset-0 bg-gradient-to-br from-purple-600 via-blue-600 to-purple-700 flex flex-col items-center justify-between py-20 px-6 z-50">
      
      {/* Header */}
      <div className="text-center text-white">
        <motion.p 
          className="text-sm font-medium opacity-90 mb-2"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          Incoming Call
        </motion.p>
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          {isKnown && (
            <div className="inline-block px-3 py-1 bg-white bg-opacity-20 rounded-full text-xs mb-3">
              Known Contact
            </div>
          )}
        </motion.div>
      </div>

      {/* Caller Avatar with Pulse Animation */}
      <div className="relative flex items-center justify-center">
        {/* Pulse Rings */}
        <motion.div
          className="absolute w-48 h-48 rounded-full bg-white opacity-10"
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.3, 0, 0.3],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        />
        <motion.div
          className="absolute w-48 h-48 rounded-full bg-white opacity-10"
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.3, 0, 0.3],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut",
            delay: 0.5
          }}
        />
        <motion.div
          className="absolute w-48 h-48 rounded-full bg-white opacity-10"
          animate={{
            scale: [1, 1.5, 1],
            opacity: [0.3, 0, 0.3],
          }}
          transition={{
            duration: 2,
            repeat: Infinity,
            ease: "easeInOut",
            delay: 1
          }}
        />

        {/* Avatar */}
        <motion.div
          className="relative w-32 h-32 rounded-full bg-white shadow-2xl flex items-center justify-center"
          animate={{
            scale: [1, 1.05, 1],
          }}
          transition={{
            duration: 1,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        >
          {isKnown ? (
            <span className="text-5xl font-bold text-purple-600">
              {callerName.charAt(0).toUpperCase()}
            </span>
          ) : (
            <Phone className="text-purple-600" size={48} />
          )}
        </motion.div>
      </div>

      {/* Caller Info */}
      <div className="text-center text-white space-y-2">
        <motion.h2 
          className="text-3xl font-bold"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          {callerName}
        </motion.h2>
        <motion.p 
          className="text-lg font-mono opacity-90"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          {phoneNumber}
        </motion.p>
        
        {/* Ringing Text with Animation */}
        <motion.div
          className="flex items-center justify-center gap-2 mt-4"
          animate={{
            opacity: [1, 0.5, 1],
          }}
          transition={{
            duration: 1.5,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        >
          <div className="w-2 h-2 bg-white rounded-full"></div>
          <p className="text-sm font-medium">Ringing...</p>
          <div className="w-2 h-2 bg-white rounded-full"></div>
        </motion.div>
      </div>

      {/* Action Buttons */}
      <motion.div 
        className="flex items-center gap-20"
        initial={{ opacity: 0, y: 50 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.5 }}
      >
        {/* Reject Button */}
        <button
          onClick={onReject}
          className="relative group"
        >
          <motion.div
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            className="w-20 h-20 rounded-full bg-red-500 shadow-2xl flex items-center justify-center cursor-pointer"
          >
            <PhoneOff className="text-white" size={32} />
          </motion.div>
          <p className="text-white text-sm mt-3 font-medium">Decline</p>
        </button>

        {/* Accept Button */}
        <button
          onClick={onAccept}
          className="relative group"
        >
          <motion.div
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            animate={{
              boxShadow: [
                '0 0 0 0 rgba(34, 197, 94, 0.7)',
                '0 0 0 20px rgba(34, 197, 94, 0)',
              ],
            }}
            transition={{
              duration: 1.5,
              repeat: Infinity,
              ease: "easeInOut"
            }}
            className="w-20 h-20 rounded-full bg-green-500 shadow-2xl flex items-center justify-center cursor-pointer"
          >
            <Phone className="text-white" size={32} />
          </motion.div>
          <p className="text-white text-sm mt-3 font-medium">Accept</p>
        </button>
      </motion.div>

      {/* Bottom Hint */}
      <motion.div
        className="text-center text-white text-xs opacity-60"
        initial={{ opacity: 0 }}
        animate={{ opacity: 0.6 }}
        transition={{ duration: 1, delay: 1 }}
      >
        <p>Powered by Titan AI</p>
      </motion.div>

    </div>
  )
}