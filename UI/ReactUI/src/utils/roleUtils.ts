import { UserRole } from '@/types';

/**
 * Check if a user has any of the required roles
 * @param userRoles - Array of user roles
 * @param requiredRoles - Array of required roles
 * @returns boolean - true if user has at least one required role
 */
export const hasRequiredRole = (userRoles: string[], requiredRoles: UserRole[]): boolean => {
  if (!requiredRoles || requiredRoles.length === 0) {
    return true; // No role requirement, allow access
  }
  
  if (!userRoles || userRoles.length === 0) {
    return false; // No user roles, deny access
  }
  
  return requiredRoles.some(role => userRoles.includes(role));
};

/**
 * Check if a user has a specific role
 * @param userRoles - Array of user roles
 * @param role - Specific role to check
 * @returns boolean - true if user has the role
 */
export const hasRole = (userRoles: string[], role: UserRole): boolean => {
  return userRoles && userRoles.includes(role);
};

/**
 * Check if a user is an admin
 * @param userRoles - Array of user roles
 * @returns boolean - true if user has ROLE_ADMIN
 */
export const isAdmin = (userRoles: string[]): boolean => {
  return hasRole(userRoles, 'ROLE_ADMIN');
};

/**
 * Check if a user is a vendor
 * @param userRoles - Array of user roles
 * @returns boolean - true if user has ROLE_VENDOR
 */
export const isVendor = (userRoles: string[]): boolean => {
  return hasRole(userRoles, 'ROLE_VENDOR');
};

/**
 * Check if a user is a provider
 * @param userRoles - Array of user roles
 * @returns boolean - true if user has ROLE_PROVIDER
 */
export const isProvider = (userRoles: string[]): boolean => {
  return hasRole(userRoles, 'ROLE_PROVIDER');
};
