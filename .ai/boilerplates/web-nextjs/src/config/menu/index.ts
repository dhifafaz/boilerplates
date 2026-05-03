import { appMenu } from './app.menu'
import { administratorMenu } from './administrator.menu'
import { MenuItem } from '@/types/menu'

export function getMenuItems(isAdmin = false): MenuItem[] {
  return isAdmin ? administratorMenu : appMenu
}
