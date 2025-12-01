// DOM manipulation utilities

// Check if element is visible in viewport
export const isElementVisible = (element) => {
  if (!element) return false

  const rect = element.getBoundingClientRect()
  return (
    rect.top >= 0 &&
    rect.left >= 0 &&
    rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
    rect.right <= (window.innerWidth || document.documentElement.clientWidth)
  )
}

// Get element offset from document
export const getElementOffset = (element) => {
  if (!element) return { top: 0, left: 0 }

  const rect = element.getBoundingClientRect()
  const scrollLeft = window.pageXOffset || document.documentElement.scrollLeft
  const scrollTop = window.pageYOffset || document.documentElement.scrollTop

  return {
    top: rect.top + scrollTop,
    left: rect.left + scrollLeft
  }
}

// Smooth scroll to element
export const scrollToElement = (element, offset = 0, behavior = 'smooth') => {
  if (!element) return

  const elementTop = getElementOffset(element).top - offset

  window.scrollTo({
    top: elementTop,
    behavior
  })
}

// Get scroll position
export const getScrollPosition = () => {
  return {
    x: window.pageXOffset || document.documentElement.scrollLeft,
    y: window.pageYOffset || document.documentElement.scrollTop
  }
}

// Set scroll position
export const setScrollPosition = (x = 0, y = 0, behavior = 'smooth') => {
  window.scrollTo({
    top: y,
    left: x,
    behavior
  })
}

// Check if element has class
export const hasClass = (element, className) => {
  if (!element || !className) return false
  return element.classList.contains(className)
}

// Add class to element
export const addClass = (element, className) => {
  if (!element || !className) return
  element.classList.add(className)
}

// Remove class from element
export const removeClass = (element, className) => {
  if (!element || !className) return
  element.classList.remove(className)
}

// Toggle class on element
export const toggleClass = (element, className) => {
  if (!element || !className) return
  element.classList.toggle(className)
}

// Get element by selector with context
export const querySelector = (selector, context = document) => {
  if (!selector) return null
  return context.querySelector(selector)
}

// Get elements by selector with context
export const querySelectorAll = (selector, context = document) => {
  if (!selector) return []
  return Array.from(context.querySelectorAll(selector))
}

// Create element with attributes and content
export const createElement = (tagName, attributes = {}, content = '') => {
  if (!tagName) return null

  const element = document.createElement(tagName)

  // Set attributes
  Object.entries(attributes).forEach(([key, value]) => {
    if (key === 'className') {
      element.className = value
    } else if (key === 'style' && typeof value === 'object') {
      Object.assign(element.style, value)
    } else if (key.startsWith('on') && typeof value === 'function') {
      const eventName = key.slice(2).toLowerCase()
      // For scroll/touch/wheel related events, prefer passive listeners when the
      // handler does not call preventDefault. Most handlers don't, so using
      // passive: true improves scrolling performance and avoids the
      // "Added non-passive event listener" warning in modern browsers.
      const passiveEvents = new Set(['touchstart', 'touchmove', 'touchend', 'wheel', 'scroll', 'mousewheel'])

      if (passiveEvents.has(eventName)) {
        try {
          element.addEventListener(eventName, value, { passive: true })
        } catch (e) {
          // Older browsers might not support options object; fall back to boolean
          element.addEventListener(eventName, value, false)
        }
      } else {
        element.addEventListener(eventName, value)
      }
    } else {
      element.setAttribute(key, value)
    }
  })

  // Set content
  if (content) {
    element.innerHTML = content
  }

  return element
}

// Remove element
export const removeElement = (element) => {
  if (!element || !element.parentNode) return
  element.parentNode.removeChild(element)
}

// Insert element after another element
export const insertAfter = (newElement, referenceElement) => {
  if (!newElement || !referenceElement || !referenceElement.parentNode) return
  referenceElement.parentNode.insertBefore(newElement, referenceElement.nextSibling)
}

// Insert element before another element
export const insertBefore = (newElement, referenceElement) => {
  if (!newElement || !referenceElement || !referenceElement.parentNode) return
  referenceElement.parentNode.insertBefore(newElement, referenceElement)
}

// Replace element
export const replaceElement = (newElement, oldElement) => {
  if (!newElement || !oldElement || !oldElement.parentNode) return
  oldElement.parentNode.replaceChild(newElement, oldElement)
}

// Get element dimensions
export const getElementDimensions = (element) => {
  if (!element) return { width: 0, height: 0 }

  const rect = element.getBoundingClientRect()
  return {
    width: rect.width,
    height: rect.height
  }
}

// Set element dimensions
export const setElementDimensions = (element, width, height) => {
  if (!element) return

  if (width !== undefined) {
    element.style.width = typeof width === 'number' ? `${width}px` : width
  }

  if (height !== undefined) {
    element.style.height = typeof height === 'number' ? `${height}px` : height
  }
}

// Get computed style
export const getComputedStyle = (element, property) => {
  if (!element) return ''

  const computed = window.getComputedStyle(element)
  return property ? computed.getPropertyValue(property) : computed
}

// Set CSS custom property
export const setCSSVariable = (element, property, value) => {
  if (!element || !property) return

  const root = element === document.documentElement ? element : document.documentElement
  root.style.setProperty(property, value)
}

// Get CSS custom property
export const getCSSVariable = (property, element = document.documentElement) => {
  if (!property) return ''

  return getComputedStyle(element, property).trim()
}

// Check if element matches selector
export const matchesSelector = (element, selector) => {
  if (!element || !selector) return false

  const matches = element.matches ||
                  element.webkitMatchesSelector ||
                  element.mozMatchesSelector ||
                  element.msMatchesSelector

  return matches ? matches.call(element, selector) : false
}

// Find closest ancestor matching selector
export const closest = (element, selector) => {
  if (!element || !selector) return null

  if (matchesSelector(element, selector)) return element

  return element.parentElement ? closest(element.parentElement, selector) : null
}

// Get siblings of element
export const getSiblings = (element) => {
  if (!element || !element.parentNode) return []

  return Array.from(element.parentNode.children).filter(child => child !== element)
}

// Get next sibling
export const getNextSibling = (element) => {
  if (!element) return null
  return element.nextElementSibling
}

// Get previous sibling
export const getPreviousSibling = (element) => {
  if (!element) return null
  return element.previousElementSibling
}

// Focus element
export const focusElement = (element) => {
  if (!element || typeof element.focus !== 'function') return
  element.focus()
}

// Blur element
export const blurElement = (element) => {
  if (!element || typeof element.blur !== 'function') return
  element.blur()
}

// Check if element is focused
export const isElementFocused = (element) => {
  if (!element) return false
  return element === document.activeElement
}

// Get form data from form element
export const getFormData = (formElement) => {
  if (!formElement || formElement.tagName !== 'FORM') return {}

  const formData = new FormData(formElement)
  const data = {}

  for (const [key, value] of formData.entries()) {
    if (data[key]) {
      if (Array.isArray(data[key])) {
        data[key].push(value)
      } else {
        data[key] = [data[key], value]
      }
    } else {
      data[key] = value
    }
  }

  return data
}

// Set form data to form element
export const setFormData = (formElement, data) => {
  if (!formElement || formElement.tagName !== 'FORM' || !data) return

  Object.entries(data).forEach(([key, value]) => {
    const inputs = formElement.querySelectorAll(`[name="${key}"]`)

    inputs.forEach(input => {
      if (input.type === 'checkbox' || input.type === 'radio') {
        if (Array.isArray(value)) {
          input.checked = value.includes(input.value)
        } else {
          input.checked = input.value === value
        }
      } else {
        input.value = value
      }
    })
  })
}

// Clear form
export const clearForm = (formElement) => {
  if (!formElement || formElement.tagName !== 'FORM') return

  const inputs = formElement.querySelectorAll('input, textarea, select')
  inputs.forEach(input => {
    if (input.type === 'checkbox' || input.type === 'radio') {
      input.checked = false
    } else {
      input.value = ''
    }
  })
}

// Serialize form to URL encoded string
export const serializeForm = (formElement) => {
  if (!formElement || formElement.tagName !== 'FORM') return ''

  const formData = new FormData(formElement)
  const params = new URLSearchParams()

  for (const [key, value] of formData.entries()) {
    params.append(key, value)
  }

  return params.toString()
}

// Debounce function for DOM events
export const debounce = (func, wait, immediate = false) => {
  let timeout

  return function executedFunction(...args) {
    const later = () => {
      timeout = null
      if (!immediate) func(...args)
    }

    const callNow = immediate && !timeout

    clearTimeout(timeout)
    timeout = setTimeout(later, wait)

    if (callNow) func(...args)
  }
}

// Throttle function for DOM events
export const throttle = (func, limit) => {
  let inThrottle

  return function executedFunction(...args) {
    if (!inThrottle) {
      func.apply(this, args)
      inThrottle = true
      setTimeout(() => inThrottle = false, limit)
    }
  }
}