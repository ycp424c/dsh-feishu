import type { Application } from './contracts/index.js'
export { contractVersion } from './contracts/index.js'
export const baseVersion: string
export const name: string
export const inject: string[]
export const orchestrationInject: string[]
export function createApplication(ctx: unknown, config: Record<string, unknown>, application?: Application): Promise<Record<string, unknown>>
export function apply(ctx: unknown, config?: Record<string, unknown>): Promise<void>
