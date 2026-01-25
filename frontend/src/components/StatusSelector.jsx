/**
 * Status Selector Component
 * Modal to change Om's availability status
 */

import { X, Check, User, Car, Briefcase, Coffee } from 'lucide-react'
import { motion } from 'framer-motion'
import { useState } from 'react'

const STATUS_OPTIONS = [
  {
    value: 'AVAILABLE',
    label: 'Available',
    icon: Check,
    color: 'green',
    description: 'Ready to take calls',
    bgClass: 'bg-green-50 border-green-200 hover:bg-green-100',
    iconClass: 'text-green-600',
    badgeClass: 'bg-green-100 text-green-700'
  },
  {
    value: 'BUSY',
    label: 'Busy',
    icon: User,
    color: 'red',
    description: 'Working on something',
    bgClass: 'bg-red-50 border-red-200 hover:bg-red-100',
    iconClass: 'text-red-600',
    badgeClass: 'bg-red-100 text-red-700'
  },
  {
    value: 'DRIVING',
    label: 'Driving',
    icon: Car,
    color: 'yellow',
    description: 'On the road',
    bgClass: 'bg-yellow-50 border-yellow-200 hover:bg-yellow-100',
    iconClass: 'text-yellow-600',
    badgeClass: 'bg-yellow-100 text-yellow-700'
  },
  {
    value: 'IN_MEETING',
    label: 'In Meeting',
    icon: Briefcase,
    color: 'blue',
    description: 'Cannot be disturbed',
    bgClass: 'bg-blue-50 border-blue-200 hover:bg-blue-100',
    iconClass: 'text-blue-600',
    badgeClass: 'bg-blue-100 text-blue-700'
  }
]

export default function StatusSelector({ isOpen, currentStatus, onClose, onStatusChange }) {
  const [selectedStatus, setSelectedStatus] = useState(currentStatus)
  const [isUpdating, setIsUpdating] = useState(false)

  if (!isOpen) return null

  const handleStatusSelect = (status) => {
    setSelectedStatus(status)
  }

  const handleConfirm = async () => {
    if (selectedStatus === currentStatus) {
      onClose()
      return
    }

    setIsUpdating(true)
    try {
      await onStatusChange(selectedStatus)
      setTimeout(() => {
        setIsUpdating(false)
        onClose()
      }, 500)
    } catch (error) {
      console.error('Failed to update status:', error)
      setIsUpdating(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fade-in">
      <motion.div 
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.3 }}
        className="bg-white rounded-3xl p-8 max-w-lg w-full mx-4 shadow-2xl"
      >
        
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold">Change Status</h2>
            <p className="text-gray-500 text-sm mt-1">Select Om's availability</p>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        {/* Current Status Display */}
        <div className="mb-6 p-4 bg-gray-50 rounded-xl">
          <p className="text-xs text-gray-600 mb-2">Current Status</p>
          <div className="flex items-center gap-2">
            {STATUS_OPTIONS.find(s => s.value === currentStatus) && (
              <>
                {(() => {
                  const CurrentIcon = STATUS_OPTIONS.find(s => s.value === currentStatus).icon
                  return <CurrentIcon size={20} className={STATUS_OPTIONS.find(s => s.value === currentStatus).iconClass} />
                })()}
                <span className="font-semibold">
                  {STATUS_OPTIONS.find(s => s.value === currentStatus).label}
                </span>
              </>
            )}
          </div>
        </div>

        {/* Status Options Grid */}
        <div className="space-y-3 mb-6">
          {STATUS_OPTIONS.map((status) => {
            const Icon = status.icon
            const isSelected = selectedStatus === status.value
            const isCurrent = currentStatus === status.value

            return (
              <motion.button
                key={status.value}
                onClick={() => handleStatusSelect(status.value)}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className={`w-full p-4 border-2 rounded-2xl transition-all text-left ${
                  isSelected 
                    ? `${status.bgClass} border-${status.color}-400 shadow-lg` 
                    : 'bg-white border-gray-200 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center gap-4">
                  {/* Icon */}
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                    isSelected ? status.badgeClass : 'bg-gray-100'
                  }`}>
                    <Icon size={24} className={isSelected ? status.iconClass : 'text-gray-600'} />
                  </div>

                  {/* Label & Description */}
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="font-semibold text-lg">{status.label}</h3>
                      {isCurrent && (
                        <span className="text-xs px-2 py-0.5 bg-purple-100 text-purple-700 rounded-full">
                          Current
                        </span>
                      )}
                    </div>
                    <p className="text-sm text-gray-600">{status.description}</p>
                  </div>

                  {/* Check Mark */}
                  {isSelected && (
                    <motion.div
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      className={`w-8 h-8 rounded-full ${status.badgeClass} flex items-center justify-center`}
                    >
                      <Check size={18} className={status.iconClass} />
                    </motion.div>
                  )}
                </div>
              </motion.button>
            )
          })}
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3">
          <button
            onClick={onClose}
            className="flex-1 py-3 px-4 border-2 border-gray-300 text-gray-700 rounded-xl font-semibold hover:bg-gray-50 transition-all"
          >
            Cancel
          </button>
          <button
            onClick={handleConfirm}
            disabled={isUpdating || selectedStatus === currentStatus}
            className="flex-1 py-3 px-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-xl font-semibold hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            {isUpdating ? (
              <>
                <div className="loading-spinner"></div>
                Updating...
              </>
            ) : (
              <>
                <Check size={20} />
                Update Status
              </>
            )}
          </button>
        </div>

        {/* Info Note */}
        <p className="text-xs text-gray-400 text-center mt-4">
          Your status helps Titan AI respond appropriately to callers
        </p>

      </motion.div>
    </div>
  )
}