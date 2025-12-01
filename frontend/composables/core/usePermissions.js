// Permissions composable
import { computed } from 'vue'
import { PERMISSIONS, ROLES, ROLE_PERMISSIONS } from '../constants/permissions'
import { useAuth } from './useAuth'

export function usePermissions() {
  const { user, hasRole } = useAuth()

  // Check if user has specific permission
  const hasPermission = (permission) => {
    if (!user.value) return false

    // Admin has all permissions
    if (hasRole(ROLES.ADMIN)) return true

    // Check user's direct permissions
    if (user.value.permissions && user.value.permissions.includes(permission)) {
      return true
    }

    // Check role-based permissions
    const userRole = user.value.role
    if (userRole && ROLE_PERMISSIONS[userRole]) {
      return ROLE_PERMISSIONS[userRole].includes(permission) ||
             ROLE_PERMISSIONS[userRole].includes('*')
    }

    return false
  }

  // Check if user has any of the permissions
  const hasAnyPermission = (permissions) => {
    return permissions.some(permission => hasPermission(permission))
  }

  // Check if user has all permissions
  const hasAllPermissions = (permissions) => {
    return permissions.every(permission => hasPermission(permission))
  }

  // Get all user permissions (including role-based)
  const getUserPermissions = () => {
    if (!user.value) return []

    const permissions = new Set()

    // Add direct permissions
    if (user.value.permissions) {
      user.value.permissions.forEach(perm => permissions.add(perm))
    }

    // Add role-based permissions
    const userRole = user.value.role
    if (userRole && ROLE_PERMISSIONS[userRole]) {
      ROLE_PERMISSIONS[userRole].forEach(perm => permissions.add(perm))
    }

    return Array.from(permissions)
  }

  // Check if user can access a resource
  const canAccess = (resource, action = 'read') => {
    const permission = `${resource}:${action}`
    return hasPermission(permission)
  }

  // Computed properties for common permissions
  const canReadFarmlands = computed(() => hasPermission(PERMISSIONS.FARMLAND_READ))
  const canCreateFarmlands = computed(() => hasPermission(PERMISSIONS.FARMLAND_CREATE))
  const canUpdateFarmlands = computed(() => hasPermission(PERMISSIONS.FARMLAND_UPDATE))
  const canDeleteFarmlands = computed(() => hasPermission(PERMISSIONS.FARMLAND_DELETE))

  const canReadSensors = computed(() => hasPermission(PERMISSIONS.SENSOR_READ))
  const canCreateSensors = computed(() => hasPermission(PERMISSIONS.SENSOR_CREATE))
  const canUpdateSensors = computed(() => hasPermission(PERMISSIONS.SENSOR_UPDATE))
  const canDeleteSensors = computed(() => hasPermission(PERMISSIONS.SENSOR_DELETE))

  const canReadReports = computed(() => hasPermission(PERMISSIONS.REPORT_READ))
  const canCreateReports = computed(() => hasPermission(PERMISSIONS.REPORT_CREATE))
  const canExportReports = computed(() => hasPermission(PERMISSIONS.REPORT_EXPORT))

  const canManageUsers = computed(() => hasPermission(PERMISSIONS.USER_MANAGE))
  const canManageGroups = computed(() => hasPermission(PERMISSIONS.GROUP_MANAGE))

  return {
    // Basic functions
    hasPermission,
    hasAnyPermission,
    hasAllPermissions,
    getUserPermissions,
    canAccess,

    // Common permission checks
    canReadFarmlands,
    canCreateFarmlands,
    canUpdateFarmlands,
    canDeleteFarmlands,

    canReadSensors,
    canCreateSensors,
    canUpdateSensors,
    canDeleteSensors,

    canReadReports,
    canCreateReports,
    canExportReports,

    canManageUsers,
    canManageGroups
  }
}