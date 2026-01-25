/**
 * Phone Input Component
 * Modal to enter phone number before initiating call
 */

import { useState } from 'react'
import { Phone, X } from 'lucide-react'

export default function PhoneInput({ isOpen, onClose, onSubmit }) {
  const [phoneNumber, setPhoneNumber] = useState('')
  const [error, setError] = useState('')

  if (!isOpen) return null

  const handleSubmit = (e) => {
    e.preventDefault()
    
    // Validation
    if (!phoneNumber.trim()) {
      setError('Phone number is required')
      return
    }

    if (phoneNumber.length < 10) {
      setError('Phone number must be at least 10 digits')
      return
    }

    // Add + prefix if missing
    const formattedNumber = phoneNumber.startsWith('+') 
      ? phoneNumber 
      : '+' + phoneNumber.replace(/\D/g, '')

    onSubmit(formattedNumber)
    setPhoneNumber('')
    setError('')
  }

  const handleQuickSelect = (number) => {
    setPhoneNumber(number)
    setError('')
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fade-in">
      <div className="bg-white rounded-3xl p-8 max-w-md w-full mx-4 animate-slide-up shadow-2xl">
        
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold flex items-center gap-2">
            <Phone className="text-purple-600" size={28} />
            Start Call
          </h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          
          {/* Phone Number Input */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Phone Number
            </label>
            <input
              type="tel"
              value={phoneNumber}
              onChange={(e) => {
                setPhoneNumber(e.target.value)
                setError('')
              }}
              placeholder="+91 98765 43210"
              className="w-full px-4 py-3 border-2 border-gray-300 rounded-xl focus:border-purple-500 focus:outline-none text-lg font-mono"
              autoFocus
            />
            {error && (
              <p className="text-red-500 text-sm mt-2">{error}</p>
            )}
          </div>

          {/* Quick Select */}
          <div>
            <p className="text-sm font-medium text-gray-700 mb-3">Quick Select (Known Contacts)</p>
            <div className="space-y-2">
              <button
                type="button"
                onClick={() => handleQuickSelect('+919876543210')}
                className="w-full p-3 bg-gray-50 hover:bg-purple-50 border border-gray-200 hover:border-purple-300 rounded-xl transition-all text-left"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center">
                    <span className="font-semibold text-purple-700">K</span>
                  </div>
                  <div>
                    <p className="font-medium">Krishna</p>
                    <p className="text-sm text-gray-500 font-mono">+91 98765 43210</p>
                  </div>
                </div>
              </button>

              <button
                type="button"
                onClick={() => handleQuickSelect('+918888888888')}
                className="w-full p-3 bg-gray-50 hover:bg-purple-50 border border-gray-200 hover:border-purple-300 rounded-xl transition-all text-left"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                    <span className="font-semibold text-blue-700">R</span>
                  </div>
                  <div>
                    <p className="font-medium">Rajesh Kumar</p>
                    <p className="text-sm text-gray-500 font-mono">+91 88888 88888</p>
                  </div>
                </div>
              </button>
            </div>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            className="w-full py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-xl font-semibold hover:shadow-lg transform hover:scale-105 transition-all flex items-center justify-center gap-2"
          >
            <Phone size={20} />
            Start Call
          </button>

        </form>

        {/* Help Text */}
        <p className="text-xs text-gray-500 text-center mt-4">
          Enter a phone number with country code (e.g., +91 for India)
        </p>

      </div>
    </div>
  )
}