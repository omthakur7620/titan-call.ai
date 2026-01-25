/**
 * Web Speech API Wrapper
 * Handles speech recognition (STT) and speech synthesis (TTS) in browser
 */

class SpeechAPI {
  constructor() {
    // Initialize Speech Recognition
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    
    if (!SpeechRecognition) {
      console.warn('Speech Recognition not supported in this browser')
      this.recognition = null
    } else {
      this.recognition = new SpeechRecognition()
      
      // OPTIMIZED SETTINGS FOR BETTER ACCURACY
      this.recognition.continuous = true  // Keep listening
      this.recognition.interimResults = true  // Show interim results
      this.recognition.lang = 'en-IN'  // Indian English
      this.recognition.maxAlternatives = 5  // Get top 5 interpretations for better accuracy
      
      // Additional optimizations
      if (this.recognition.grammars !== undefined) {
        // Add common phrases to improve recognition
        const speechRecognitionList = new (window.SpeechGrammarList || window.webkitSpeechGrammarList)()
        const grammar = '#JSGF V1.0; grammar phrases; public <phrase> = urgent | urgently | emergency | important | critical | busy | available | meeting | driving ;'
        speechRecognitionList.addFromString(grammar, 1)
        this.recognition.grammars = speechRecognitionList
      }
    }

    // Initialize Speech Synthesis
    this.synthesis = window.speechSynthesis
    this.currentUtterance = null
    this.isListening = false
    this.isSpeaking = false

    // For tracking complete sentences
    this.interimTranscript = ''
    this.finalTranscript = ''
    this.silenceTimer = null
    this.SILENCE_DELAY = 2500  // Increased to 2.5 seconds for better accuracy
    this.lastSpeechTime = null

    // Get available voices
    this.voices = []
    this.loadVoices()
  }

  /**
   * Load available voices
   */
  loadVoices() {
    this.voices = this.synthesis.getVoices()
    
    // Reload voices when they change (Chrome requirement)
    if (this.synthesis.onvoiceschanged !== undefined) {
      this.synthesis.onvoiceschanged = () => {
        this.voices = this.synthesis.getVoices()
      }
    }
  }

  /**
   * Get best voice for JARVIS-like speech
   */
  getBestVoice() {
    // Prefer male voices with UK/US accent
    const preferredVoices = [
      'Google UK English Male',
      'Microsoft David Desktop',
      'Alex',
      'Google US English Male'
    ]

    for (const voiceName of preferredVoices) {
      const voice = this.voices.find(v => v.name.includes(voiceName))
      if (voice) return voice
    }

    // Fallback to any male voice
    const maleVoice = this.voices.find(v => 
      v.name.toLowerCase().includes('male') ||
      v.name.toLowerCase().includes('david') ||
      v.name.toLowerCase().includes('alex')
    )

    return maleVoice || this.voices[0]
  }

  /**
   * Speak text using Text-to-Speech
   */
  speak(text, onStart, onEnd, onError) {
    return new Promise((resolve, reject) => {
      // Cancel any ongoing speech
      this.stopSpeaking()

      const utterance = new SpeechSynthesisUtterance(text)
      
      // Configure voice
      utterance.voice = this.getBestVoice()
      utterance.rate = 0.9 // Slightly slower for clarity
      utterance.pitch = 0.9 // Slightly deeper
      utterance.volume = 1.0

      // Event handlers
      utterance.onstart = () => {
        this.isSpeaking = true
        if (onStart) onStart()
      }

      utterance.onend = () => {
        this.isSpeaking = false
        this.currentUtterance = null
        if (onEnd) onEnd()
        resolve()
      }

      utterance.onerror = (event) => {
        this.isSpeaking = false
        this.currentUtterance = null
        console.error('Speech synthesis error:', event)
        if (onError) onError(event)
        reject(event)
      }

      this.currentUtterance = utterance
      this.synthesis.speak(utterance)
    })
  }

  /**
   * Stop current speech
   */
  stopSpeaking() {
    if (this.synthesis.speaking) {
      this.synthesis.cancel()
    }
    this.isSpeaking = false
    this.currentUtterance = null
  }

  /**
   * Listen for speech input with enhanced accuracy
   */
  listen(onResult, onError, onStart, onEnd, onInterim) {
    if (!this.recognition) {
      const error = new Error('Speech recognition not supported')
      if (onError) onError(error)
      return Promise.reject(error)
    }

    return new Promise((resolve, reject) => {
      // Stop any ongoing recognition
      this.stopListening()

      // Reset transcripts
      this.finalTranscript = ''
      this.interimTranscript = ''
      this.lastSpeechTime = Date.now()

      this.recognition.onstart = () => {
        this.isListening = true
        if (onStart) onStart()
        console.log('🎤 Listening with enhanced accuracy...')
      }

      this.recognition.onresult = (event) => {
        let interim = ''
        let final = ''
        let bestConfidence = 0

        // Process all results and pick best alternative
        for (let i = event.resultIndex; i < event.results.length; i++) {
          const result = event.results[i]
          
          // Check all alternatives and pick the best one
          let bestTranscript = result[0].transcript
          let bestConf = result[0].confidence
          
          // Compare alternatives
          for (let j = 1; j < Math.min(result.length, 5); j++) {
            if (result[j].confidence > bestConf) {
              bestTranscript = result[j].transcript
              bestConf = result[j].confidence
            }
          }
          
          if (result.isFinal) {
            final += bestTranscript + ' '
            bestConfidence = bestConf
          } else {
            interim += bestTranscript
          }
        }

        // Update last speech time
        this.lastSpeechTime = Date.now()

        // Update transcripts
        if (final) {
          this.finalTranscript += final
          console.log(`✅ Final (${(bestConfidence * 100).toFixed(0)}%):`, final.trim())
        }

        this.interimTranscript = interim

        // Show interim results to user
        if (onInterim && interim) {
          onInterim(interim, false)
        }

        // Clear existing silence timer
        if (this.silenceTimer) {
          clearTimeout(this.silenceTimer)
        }

        // Set new silence timer - wait for silence before finalizing
        this.silenceTimer = setTimeout(() => {
          // Check if enough time has passed since last speech
          const timeSinceLastSpeech = Date.now() - this.lastSpeechTime
          
          if (this.finalTranscript.trim() && timeSinceLastSpeech >= this.SILENCE_DELAY) {
            console.log('🛑 Silence detected, finalizing:', this.finalTranscript.trim())
            
            const result = this.finalTranscript.trim()
            
            if (onResult) onResult(result, bestConfidence)
            
            // Stop recognition
            this.stopListening()
            this.resolved = true
            resolve(result)
          }
        }, this.SILENCE_DELAY)
      }

      this.recognition.onerror = (event) => {
        // Ignore benign errors
        if (event.error === 'no-speech' || event.error === 'aborted') {
          console.log('Speech recognition:', event.error)
          return
        }
        
        console.error('Speech recognition error:', event.error)
        this.isListening = false
        
        if (onError) onError(event)
        
        // Don't reject on minor errors, keep trying
        if (event.error !== 'network' && event.error !== 'not-allowed') {
          return
        }
        
        reject(event)
      }

      this.recognition.onend = () => {
        this.isListening = false
        
        // Clear silence timer
        if (this.silenceTimer) {
          clearTimeout(this.silenceTimer)
          this.silenceTimer = null
        }
        
        if (onEnd) onEnd()
        
        // If we have a final transcript but haven't resolved yet, resolve now
        if (this.finalTranscript.trim() && !this.resolved) {
          console.log('🏁 Recognition ended, returning:', this.finalTranscript.trim())
          this.resolved = true
          resolve(this.finalTranscript.trim())
        }
      }

      // Start recognition
      try {
        this.resolved = false
        this.recognition.start()
      } catch (error) {
        console.error('Failed to start recognition:', error)
        reject(error)
      }
    })
  }

  /**
   * Stop listening
   */
  stopListening() {
    if (this.recognition && this.isListening) {
      try {
        this.recognition.stop()
      } catch (error) {
        console.error('Error stopping recognition:', error)
      }
      this.isListening = false
    }
  }

  /**
   * Check if browser supports speech features
   */
  isSupported() {
    return {
      recognition: !!this.recognition,
      synthesis: !!this.synthesis
    }
  }

  /**
   * Test speech features
   */
  async test() {
    console.log('Testing speech features...')
    
    const support = this.isSupported()
    console.log('Support:', support)
    
    if (support.synthesis) {
      console.log('Testing TTS...')
      await this.speak('Hello, this is Titan AI testing speech synthesis.')
      console.log('TTS test complete')
    }

    if (support.recognition) {
      console.log('Testing STT... Please speak now')
      try {
        const result = await this.listen(
          (text) => console.log('You said:', text),
          (error) => console.error('STT error:', error)
        )
        console.log('STT test complete:', result)
      } catch (error) {
        console.error('STT test failed:', error)
      }
    }
  }
}

// Export singleton instance
export const speechAPI = new SpeechAPI()
export default speechAPI