export function validatePassword(password: string): { valid: boolean; message: string } {
  if (password.length < 6) return { valid: false, message: '密码长度不能少于6位' }
  if (!/[A-Za-z]/.test(password)) return { valid: false, message: '密码必须包含字母' }
  if (!/\d/.test(password)) return { valid: false, message: '密码必须包含数字' }
  return { valid: true, message: '' }
}

export function validateEmail(email: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
}

export function validatePhone(phone: string): boolean {
  return /^1[3-9]\d{9}$/.test(phone)
}
