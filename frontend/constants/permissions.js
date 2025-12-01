// Permission constants and utilities

// Permission levels
export const PERMISSION_LEVELS = {
  NONE: 0,
  READ: 1,
  WRITE: 2,
  DELETE: 3,
  ADMIN: 4
}

// Permission categories
export const PERMISSION_CATEGORIES = {
  FARMLANDS: 'farmlands',
  SENSORS: 'sensors',
  INDICATORS: 'indicators',
  USERS: 'users',
  REPORTS: 'reports',
  SETTINGS: 'settings',
  ADMIN: 'admin'
}

// Specific permissions
export const PERMISSIONS = {
  // Farmlands permissions
  FARMLANDS_READ: 'farmlands:read',
  FARMLANDS_WRITE: 'farmlands:write',
  FARMLANDS_DELETE: 'farmlands:delete',
  FARMLANDS_ADMIN: 'farmlands:admin',

  // Sensors permissions
  SENSORS_READ: 'sensors:read',
  SENSORS_WRITE: 'sensors:write',
  SENSORS_DELETE: 'sensors:delete',
  SENSORS_ADMIN: 'sensors:admin',

  // Indicators permissions
  INDICATORS_READ: 'indicators:read',
  INDICATORS_WRITE: 'indicators:write',
  INDICATORS_DELETE: 'indicators:delete',
  INDICATORS_ADMIN: 'indicators:admin',

  // Users permissions
  USERS_READ: 'users:read',
  USERS_WRITE: 'users:write',
  USERS_DELETE: 'users:delete',
  USERS_ADMIN: 'users:admin',

  // Reports permissions
  REPORTS_READ: 'reports:read',
  REPORTS_WRITE: 'reports:write',
  REPORTS_DELETE: 'reports:delete',
  REPORTS_ADMIN: 'reports:admin',

  // Settings permissions
  SETTINGS_READ: 'settings:read',
  SETTINGS_WRITE: 'settings:write',
  SETTINGS_ADMIN: 'settings:admin',

  // Admin permissions
  ADMIN_USERS: 'admin:users',
  ADMIN_SYSTEM: 'admin:system',
  ADMIN_BACKUP: 'admin:backup',
  ADMIN_LOGS: 'admin:logs'
}

// Role definitions
export const ROLES = {
  GUEST: 'guest',
  USER: 'user',
  FARMER: 'farmer',
  TECHNICIAN: 'technician',
  MANAGER: 'manager',
  ADMIN: 'admin',
  SUPER_ADMIN: 'super_admin'
}

// Role permissions mapping
export const ROLE_PERMISSIONS = {
  [ROLES.GUEST]: [
    PERMISSIONS.FARMLANDS_READ,
    PERMISSIONS.SENSORS_READ,
    PERMISSIONS.INDICATORS_READ,
    PERMISSIONS.REPORTS_READ
  ],

  [ROLES.USER]: [
    PERMISSIONS.FARMLANDS_READ,
    PERMISSIONS.SENSORS_READ,
    PERMISSIONS.INDICATORS_READ,
    PERMISSIONS.REPORTS_READ,
    PERMISSIONS.SETTINGS_READ
  ],

  [ROLES.FARMER]: [
    PERMISSIONS.FARMLANDS_READ,
    PERMISSIONS.FARMLANDS_WRITE,
    PERMISSIONS.SENSORS_READ,
    PERMISSIONS.SENSORS_WRITE,
    PERMISSIONS.INDICATORS_READ,
    PERMISSIONS.INDICATORS_WRITE,
    PERMISSIONS.REPORTS_READ,
    PERMISSIONS.REPORTS_WRITE,
    PERMISSIONS.SETTINGS_READ,
    PERMISSIONS.SETTINGS_WRITE
  ],

  [ROLES.TECHNICIAN]: [
    PERMISSIONS.FARMLANDS_READ,
    PERMISSIONS.FARMLANDS_WRITE,
    PERMISSIONS.SENSORS_READ,
    PERMISSIONS.SENSORS_WRITE,
    PERMISSIONS.SENSORS_DELETE,
    PERMISSIONS.INDICATORS_READ,
    PERMISSIONS.INDICATORS_WRITE,
    PERMISSIONS.INDICATORS_DELETE,
    PERMISSIONS.REPORTS_READ,
    PERMISSIONS.REPORTS_WRITE,
    PERMISSIONS.SETTINGS_READ,
    PERMISSIONS.SETTINGS_WRITE
  ],

  [ROLES.MANAGER]: [
    PERMISSIONS.FARMLANDS_READ,
    PERMISSIONS.FARMLANDS_WRITE,
    PERMISSIONS.FARMLANDS_DELETE,
    PERMISSIONS.SENSORS_READ,
    PERMISSIONS.SENSORS_WRITE,
    PERMISSIONS.SENSORS_DELETE,
    PERMISSIONS.INDICATORS_READ,
    PERMISSIONS.INDICATORS_WRITE,
    PERMISSIONS.INDICATORS_DELETE,
    PERMISSIONS.REPORTS_READ,
    PERMISSIONS.REPORTS_WRITE,
    PERMISSIONS.REPORTS_DELETE,
    PERMISSIONS.USERS_READ,
    PERMISSIONS.SETTINGS_READ,
    PERMISSIONS.SETTINGS_WRITE,
    PERMISSIONS.SETTINGS_ADMIN
  ],

  [ROLES.ADMIN]: [
    ...Object.values(PERMISSIONS).filter(perm => !perm.startsWith('admin:')),
    PERMISSIONS.ADMIN_USERS,
    PERMISSIONS.ADMIN_SYSTEM
  ],

  [ROLES.SUPER_ADMIN]: [
    ...Object.values(PERMISSIONS)
  ]
}

// Permission utilities
export const permissionUtils = {
  // Check if user has permission
  hasPermission: (userPermissions, requiredPermission) => {
    if (!userPermissions || !Array.isArray(userPermissions)) return false
    return userPermissions.includes(requiredPermission)
  },

  // Check if user has any of the permissions
  hasAnyPermission: (userPermissions, requiredPermissions) => {
    if (!userPermissions || !Array.isArray(userPermissions)) return false
    if (!requiredPermissions || !Array.isArray(requiredPermissions)) return false

    return requiredPermissions.some(permission =>
      userPermissions.includes(permission)
    )
  },

  // Check if user has all permissions
  hasAllPermissions: (userPermissions, requiredPermissions) => {
    if (!userPermissions || !Array.isArray(userPermissions)) return false
    if (!requiredPermissions || !Array.isArray(requiredPermissions)) return false

    return requiredPermissions.every(permission =>
      userPermissions.includes(permission)
    )
  },

  // Get permissions for role
  getRolePermissions: (role) => {
    return ROLE_PERMISSIONS[role] || []
  },

  // Check if role has permission
  roleHasPermission: (role, permission) => {
    const rolePermissions = permissionUtils.getRolePermissions(role)
    return rolePermissions.includes(permission)
  },

  // Get permission level
  getPermissionLevel: (permission) => {
    const parts = permission.split(':')
    if (parts.length !== 2) return PERMISSION_LEVELS.NONE

    const [, action] = parts
    switch (action) {
      case 'read': return PERMISSION_LEVELS.READ
      case 'write': return PERMISSION_LEVELS.WRITE
      case 'delete': return PERMISSION_LEVELS.DELETE
      case 'admin': return PERMISSION_LEVELS.ADMIN
      default: return PERMISSION_LEVELS.NONE
    }
  },

  // Check if user has minimum permission level
  hasMinimumLevel: (userPermissions, category, minimumLevel) => {
    if (!userPermissions || !Array.isArray(userPermissions)) return false

    const categoryPermissions = userPermissions.filter(perm =>
      perm.startsWith(`${category}:`)
    )

    return categoryPermissions.some(perm => {
      const level = permissionUtils.getPermissionLevel(perm)
      return level >= minimumLevel
    })
  },

  // Get user permission level for category
  getUserLevel: (userPermissions, category) => {
    if (!userPermissions || !Array.isArray(userPermissions)) return PERMISSION_LEVELS.NONE

    const categoryPermissions = userPermissions.filter(perm =>
      perm.startsWith(`${category}:`)
    )

    let maxLevel = PERMISSION_LEVELS.NONE
    categoryPermissions.forEach(perm => {
      const level = permissionUtils.getPermissionLevel(perm)
      if (level > maxLevel) maxLevel = level
    })

    return maxLevel
  },

  // Check if user can perform action on resource
  canPerformAction: (userPermissions, resource, action) => {
    const permission = `${resource}:${action}`
    return permissionUtils.hasPermission(userPermissions, permission)
  },

  // Filter resources based on permissions
  filterByPermissions: (resources, userPermissions, action = 'read') => {
    if (!resources || !Array.isArray(resources)) return []

    return resources.filter(resource => {
      const permission = `${resource.category || resource.type}:${action}`
      return permissionUtils.hasPermission(userPermissions, permission)
    })
  },

  // Get available actions for resource
  getAvailableActions: (userPermissions, resource) => {
    const actions = ['read', 'write', 'delete', 'admin']
    const availableActions = []

    actions.forEach(action => {
      const permission = `${resource}:${action}`
      if (permissionUtils.hasPermission(userPermissions, permission)) {
        availableActions.push(action)
      }
    })

    return availableActions
  }
}

// Permission validation rules
export const PERMISSION_RULES = {
  // Resource ownership check
  OWNED_RESOURCE: 'owned_resource',

  // Time-based permissions
  TIME_RESTRICTED: 'time_restricted',

  // Location-based permissions
  LOCATION_RESTRICTED: 'location_restricted',

  // Role hierarchy
  ROLE_HIERARCHY: 'role_hierarchy'
}

// Export all permission-related constants and utilities
export {
    PERMISSIONS, PERMISSION_CATEGORIES, PERMISSION_LEVELS, PERMISSION_RULES, ROLES,
    ROLE_PERMISSIONS,
    permissionUtils
}
