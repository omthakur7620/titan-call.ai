/**
 * Call Summary Component
 * Shows detailed call summary after call ends
 */

import { X, Download, Check, AlertCircle, Clock, Phone, MessageSquare } from 'lucide-react'
import { motion } from 'framer-motion'
import { format } from 'date-fns'

export default function CallSummary({ summary, isOpen, onClose }) {
  if (!isOpen || !summary) return null

  const handleExport = () => {
    // Create JSON blob
    const dataStr = JSON.stringify(summary, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    
    // Create download link
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `call-summary-${summary.caller_name}-${Date.now()}.json`
    link.click()
    
    URL.revokeObjectURL(url)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fade-in p-4">
      <motion.div 
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.3 }}
        className="bg-white rounded-3xl max-w-2xl w-full max-h-[90vh] overflow-hidden shadow-2xl"
      >
        
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 p-6 text-white">
          <div className="flex items-start justify-between">
            <div>
              <h2 className="text-2xl font-bold mb-2">Call Summary</h2>
              <p className="text-sm opacity-90">
                {format(new Date(summary.timestamp), 'PPpp')}
              </p>
            </div>
            <button
              onClick={onClose}
              className="p-2 hover:bg-white hover:bg-opacity-20 rounded-full transition-colors"
            >
              <X size={24} />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          
          {/* Caller Info Card */}
          <div className="bg-gray-50 rounded-2xl p-5 mb-6">
            <div className="flex items-start gap-4">
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-2xl font-bold flex-shrink-0">
                {summary.caller_name.charAt(0).toUpperCase()}
              </div>
              <div className="flex-1">
                <h3 className="text-xl font-bold mb-1">{summary.caller_name}</h3>
                <div className="flex flex-wrap items-center gap-3 text-sm">
                  <div className="flex items-center gap-1 text-gray-600">
                    <Phone size={14} />
                    <span className="font-mono">{summary.phone_number}</span>
                  </div>
                  {summary.relationship && (
                    <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded-lg text-xs font-medium capitalize">
                      {summary.relationship.replace('_', ' ')}
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Key Metrics Grid */}
          <div className="grid grid-cols-2 gap-4 mb-6">
            
            {/* Urgency */}
            <div className={`p-4 rounded-2xl ${
              summary.urgency === 'HIGH' 
                ? 'bg-red-50 border-2 border-red-200' 
                : 'bg-green-50 border-2 border-green-200'
            }`}>
              <div className="flex items-center gap-2 mb-2">
                <AlertCircle size={18} className={
                  summary.urgency === 'HIGH' ? 'text-red-600' : 'text-green-600'
                } />
                <span className="text-xs font-semibold uppercase text-gray-600">Urgency</span>
              </div>
              <p className={`text-2xl font-bold ${
                summary.urgency === 'HIGH' ? 'text-red-600' : 'text-green-600'
              }`}>
                {summary.urgency}
              </p>
            </div>

            {/* Duration */}
            <div className="p-4 rounded-2xl bg-purple-50 border-2 border-purple-200">
              <div className="flex items-center gap-2 mb-2">
                <Clock size={18} className="text-purple-600" />
                <span className="text-xs font-semibold uppercase text-gray-600">Duration</span>
              </div>
              <p className="text-2xl font-bold text-purple-600">{summary.duration}</p>
            </div>

            {/* Status */}
            <div className="p-4 rounded-2xl bg-blue-50 border-2 border-blue-200">
              <div className="flex items-center gap-2 mb-2">
                <MessageSquare size={18} className="text-blue-600" />
                <span className="text-xs font-semibold uppercase text-gray-600">Status</span>
              </div>
              <p className="text-sm font-bold text-blue-600">{summary.status}</p>
            </div>

            {/* Caller Type */}
            <div className="p-4 rounded-2xl bg-gray-50 border-2 border-gray-200">
              <div className="flex items-center gap-2 mb-2">
                <Check size={18} className="text-gray-600" />
                <span className="text-xs font-semibold uppercase text-gray-600">Caller Type</span>
              </div>
              <p className="text-sm font-bold text-gray-600">
                {summary.is_known_caller ? 'Known Contact' : 'New Caller'}
              </p>
            </div>

          </div>

          {/* Message */}
          <div className="mb-6">
            <h4 className="font-semibold mb-3 flex items-center gap-2">
              <MessageSquare size={18} className="text-purple-600" />
              Main Message
            </h4>
            <div className="p-4 bg-gray-50 rounded-xl border border-gray-200">
              <p className="text-gray-700 leading-relaxed">{summary.message}</p>
            </div>
          </div>

          {/* Conversation Summary */}
          {summary.conversation_summary && (
            <div className="mb-6">
              <h4 className="font-semibold mb-3 flex items-center gap-2">
                <MessageSquare size={18} className="text-blue-600" />
                Conversation Summary
              </h4>
              <div className="p-4 bg-blue-50 rounded-xl border border-blue-200">
                <p className="text-gray-700 leading-relaxed">{summary.conversation_summary}</p>
              </div>
            </div>
          )}

          {/* Action Required */}
          <div className="mb-6">
            <h4 className="font-semibold mb-3 flex items-center gap-2">
              <Check size={18} className="text-green-600" />
              Recommended Action
            </h4>
            <div className="p-4 bg-gradient-to-r from-green-50 to-emerald-50 rounded-xl border-2 border-green-200">
              <p className="text-gray-700 font-medium">{summary.action}</p>
            </div>
          </div>

          {/* Additional Notes */}
          {summary.additional_notes && summary.additional_notes.length > 0 && (
            <div className="mb-6">
              <h4 className="font-semibold mb-3">Additional Notes</h4>
              <ul className="space-y-2">
                {summary.additional_notes.map((note, index) => (
                  <li key={index} className="flex items-start gap-2 text-sm text-gray-600">
                    <span className="text-purple-600 mt-1">•</span>
                    <span>{note}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

        </div>

        {/* Footer Actions */}
        <div className="border-t border-gray-200 p-6 bg-gray-50 flex gap-3">
          <button
            onClick={handleExport}
            className="flex-1 py-3 px-4 bg-white border-2 border-gray-300 text-gray-700 rounded-xl font-semibold hover:bg-gray-50 transition-all flex items-center justify-center gap-2"
          >
            <Download size={20} />
            Export JSON
          </button>
          <button
            onClick={onClose}
            className="flex-1 py-3 px-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-xl font-semibold hover:shadow-lg transition-all"
          >
            Close
          </button>
        </div>

      </motion.div>
    </div>
  )
}