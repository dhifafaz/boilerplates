| Name | Description |
|------|-------------|
| menu-config | Reference for all application menu definitions (ADMINISTRATOR_MENU, MANAGER_MENU). Load when adding, removing, or modifying menu items, checking existing menu IDs, or wiring up route paths. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Menu Config Skill

Load this file whenever you need to:
- Add a new menu item to `ADMINISTRATOR_MENU` or `MANAGER_MENU`
- Check if a menu id or `idParent` already exists
- Verify which path a menu maps to
- Add or change privileges on a menu entry

## File Location

```
src/config/menu/
├── administrator.menu.ts   ← ADMINISTRATOR_MENU, MANAGER_MENU, ALL_MENUS
└── (interface imported from @app/interface/config/menu.interface)
```

## Rules When Modifying Menus

- ✅ Each `id` must be unique across **both** `ADMINISTRATOR_MENU` and `MANAGER_MENU`
- ✅ `idParent` must match an existing `id` in the same array, or be `''` for top-level items
- ✅ `path` must match a registered route in `src/routes/`
- ✅ `privileges` values must use `snake_case` (e.g. `create_update`, `view-all`)
- ❌ Never duplicate an `id` — generate a new short random alphanumeric string (5–7 chars)
- ❌ Never use a `path` that does not exist in the route definitions
- ❌ Never set `privileges: null` unless the menu intentionally has no access control

## Current Menu Source

```typescript
import { IMenu } from '@app/interface/config/menu.interface'

export const ADMINISTRATOR_MENU: IMenu[] = [
  // {
  //   id: '43j21',
  //   idParent: '',
  //   display: 'Home',
  //   name: 'home',
  //   path: '/home',
  //   show: true,
  //   search: true,
  //   enabled: true,
  //   group: 'data',
  //   type: 'menu',
  //   icon: 'topic',
  //   seo: {
  //     title: 'Home',
  //     description: '',
  //   },
  //   privileges: [
  //     {
  //       label: 'View',
  //       value: 'view',
  //       description: 'View home menu',
  //       type: 'administrator',
  //     },
  //   ],
  // },
  {
    id: 'vgoif',
    idParent: '',
    display: 'Licenses',
    name: 'license',
    path: '/about/licences',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'topic',
    seo: {
      title: 'Licenses',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'qeuln',
    idParent: '',
    display: 'Administrator',
    name: 'administrator',
    path: '/administrator',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'topic',
    seo: {
      title: 'Administrator',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'ne5zz',
    idParent: 'qeuln',
    display: 'Topic',
    name: 'topic',
    path: '/administrator/topic',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'topic',
    seo: {
      title: 'Topic',
      description: '',
    },
    privileges: [
      {
        label: 'View All',
        value: 'view-all',
        description: 'View all application menu',
        type: 'administrator',
      },
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'ljshed',
    idParent: 'qeuln',
    display: 'Account Management',
    name: 'scAccount',
    path: '/administrator/sc-account',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'scAccount',
    seo: {
      title: 'Account Management',
      description: '',
    },
    privileges: [
      {
        label: 'View All',
        value: 'view-all',
        description: 'View all application menu',
        type: 'administrator',
      },
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: '2gg7b',
    idParent: 'qeuln',
    display: 'Topic Comparison',
    name: 'comparison',
    path: '/administrator/topic-comparison',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'comparison',
    seo: {
      title: 'Topic Comparison',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'bq2as',
    idParent: 'qeuln',
    display: 'Indicator',
    name: 'indicator',
    path: '/administrator/indicator',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'indicator',
    seo: {
      title: 'Indicator',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'bd5ks',
    idParent: 'qeuln',
    display: 'Survey Management',
    name: 'survey-management',
    path: '/administrator/survey-management',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'surveyManagement',
    seo: {
      title: 'Survey Management',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  // {
  //   id: 'abc17',
  //   idParent: 'qeuln',
  //   display: 'Contact List',
  //   name: 'contact-list',
  //   path: '/administrator/contact-list',
  //   show: true,
  //   search: true,
  //   enabled: true,
  //   group: 'data',
  //   type: 'menu',
  //   icon: 'contactList',
  //   seo: {
  //     title: 'Contact List',
  //     description: '',
  //   },
  //   privileges: [
  //     {
  //       label: 'View',
  //       value: 'view',
  //       description: 'View application menu',
  //       type: 'administrator',
  //     },
  //     {
  //       label: 'Create & Update',
  //       value: 'create_update',
  //       description: 'Create and update application menu',
  //       type: 'administrator',
  //     },
  //     {
  //       label: 'Delete',
  //       value: 'delete',
  //       description: 'Delete application menu',
  //       type: 'administrator',
  //     },
  //   ],
  // },
  {
    id: '4sbm5a',
    idParent: 'qeuln',
    display: 'User',
    name: 'user',
    path: '/administrator/user',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'connectionGroup',
    seo: {
      title: 'User',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: '4sbm5',
    idParent: 'qeuln',
    display: 'User Activity',
    name: 'userActivity',
    path: '/administrator/user-activity',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'history',
    seo: {
      title: 'User Activity',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'znhzx',
    idParent: 'qeuln',
    display: 'Role',
    name: 'role',
    path: '/administrator/role',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'RoleManagement',
    seo: {
      title: 'Role',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: '36uhy',
    idParent: 'qeuln',
    display: 'Group',
    name: 'group',
    path: '/administrator/group',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'workspaceMember',
    seo: {
      title: 'Group',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'rjer3',
    idParent: 'qeuln',
    display: 'Connection',
    name: 'connection',
    path: '/administrator/connection',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'connection',
    seo: {
      title: 'Connection',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'ns306',
    idParent: 'qeuln',
    display: 'Connection Group',
    name: 'connection-group',
    path: '/administrator/connection-group',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'connectionGroup',
    seo: {
      title: 'Connection Group',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'c7eic',
    idParent: 'qeuln',
    display: 'Permission',
    name: 'permission',
    path: '/administrator/permission',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'lock',
    seo: {
      title: 'Permission',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'seypi',
    idParent: 'qeuln',
    display: 'Workspace',
    name: 'workspace',
    path: '/administrator/workspace',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'apps',
    seo: {
      title: 'Workspace',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'View All',
        value: 'view-all',
        description: 'View all application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
      {
        label: 'Manage Member',
        value: 'manage_workspace_member',
        description: 'Manage mmember add update and delete access',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'hckwq',
    idParent: 'qeuln',
    display: 'Workspace Settings',
    name: 'workspace-settings',
    path: '/administrator/workspace-settings',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'apps',
    seo: {
      title: 'Workspace Settings',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'joskkeq',
    idParent: 'qeuln',
    display: 'Organization',
    name: 'organization',
    path: '/administrator/organization',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'organization',
    seo: {
      title: 'Organization',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'joskke',
    idParent: 'qeuln',
    display: 'Organization Member',
    name: 'organizationMember',
    path: '/administrator/organization-member',
    show: true,
    search: true,
    enabled: true,
    group: 'system',
    type: 'menu',
    icon: 'organizationMember',
    seo: {
      title: 'Organization Member',
      description: '',
    },
    privileges: [
      {
        label: 'View All',
        value: 'view-all',
        description: 'View all application menu',
        type: 'administrator',
      },
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  {
    id: 'xdvad',
    idParent: 'qeuln',
    display: 'System Settings',
    name: 'system-settings',
    path: '/administrator/system-settings',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    icon: 'system-settings',
    seo: {
      title: 'System Settings',
      description: '',
    },
    privileges: [
      {
        label: 'View',
        value: 'view',
        description: 'View application menu',
        type: 'administrator',
      },
      {
        label: 'Create & Update',
        value: 'create_update',
        description: 'Create and update application menu',
        type: 'administrator',
      },
      {
        label: 'Delete',
        value: 'delete',
        description: 'Delete application menu',
        type: 'administrator',
      },
    ],
  },
  // {
  //   id: 'device-system',
  //   idParent: '',
  //   display: 'Device System',
  //   name: 'device',
  //   path: '/administrator/device-system',
  //   ...
  // },
  {
    id: 'officer',
    idParent: '',
    display: 'Officer',
    name: 'officer',
    path: '/administrator/officer',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'identification-badge',
    additional: {
      container: 'boxed',
      iconType: 'phosphor',
      iconStyle: 'regular',
      iconStyleActive: 'regular',
      mainPage: false,
      enableIframe: false,
      iframeUrl: '',
      iconCode: 'E6F6',
      bgIcon: '',
      path: '',
      menuBgColorTheme: 'primary',
      redirectTo: '',
    },
    seo: { title: 'Officer', description: '' },
    privileges: [{ label: 'View', value: 'view', description: 'View application menu', type: 'administrator' }],
  },
  {
    id: 'a62da',
    idParent: '',
    display: 'Devices',
    name: 'device',
    path: '/administrator/device',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'devices',
    seo: { title: 'Device', description: '' },
    privileges: [{ label: 'View', value: 'view', description: 'View application menu', type: 'administrator' }],
  },
  {
    id: 'offender-registry',
    idParent: '',
    display: 'Offender Resgistry',
    name: 'offender-registry',
    path: '/administrator/offender-registry',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'hand-fist',
    additional: {
      container: 'boxed',
      iconType: 'phosphor',
      iconStyle: 'regular',
      iconStyleActive: 'regular',
      mainPage: false,
      enableIframe: false,
      iframeUrl: '',
      iconCode: 'E57A',
      bgIcon: '',
      path: '',
      menuBgColorTheme: 'primary',
      redirectTo: '',
    },
    seo: { title: 'Offender Resgistry', description: '' },
    privileges: [{ label: 'View', value: 'view', description: 'View application menu', type: 'administrator' }],
  },
  {
    id: 'program-assignment',
    idParent: '',
    display: 'Program Assignment',
    name: 'program-assignment',
    path: '/administrator/program-assignment',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'app-window',
    additional: {
      container: 'boxed',
      iconType: 'phosphor',
      iconStyle: 'regular',
      iconStyleActive: 'regular',
      mainPage: false,
      enableIframe: false,
      iframeUrl: '',
      iconCode: 'E5DA',
      bgIcon: '',
      path: '',
      menuBgColorTheme: 'primary',
      redirectTo: '',
    },
    seo: { title: 'Program Assignment', description: '' },
    privileges: [{ label: 'View', value: 'view', description: 'View application menu', type: 'administrator' }],
  },
  {
    id: 'aga7js',
    idParent: '',
    display: 'Team',
    name: 'team',
    path: '/administrator/team',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'team',
    seo: { title: 'Team', description: '' },
    privileges: [
      { label: 'View', value: 'view', description: 'View application menu', type: 'administrator' },
      { label: 'Create & Update', value: 'create_update', description: 'Create and update application menu', type: 'administrator' },
      { label: 'Delete', value: 'delete', description: 'Delete application menu', type: 'administrator' },
    ],
  },
  {
    id: 'hs45k2',
    idParent: '',
    display: 'Member',
    name: 'member',
    path: '/administrator/member',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'workspaceMember',
    seo: { title: 'Member', description: '' },
    privileges: [{ label: 'View', value: 'view', description: 'View application menu', type: 'administrator' }],
  },
  {
    id: 'xkqwe',
    idParent: '',
    display: 'Case Type',
    name: 'case-type',
    path: '/administrator/case-type',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'caseType',
    seo: { title: 'Case Type', description: '' },
    privileges: [
      { label: 'View', value: 'view', description: 'View application menu', type: 'administrator' },
      { label: 'Create & Update', value: 'create_update', description: 'Create and update application menu', type: 'administrator' },
      { label: 'Delete', value: 'delete', description: 'Delete application menu', type: 'administrator' },
    ],
  },
  {
    id: '7hsda',
    idParent: '',
    display: 'Poi',
    name: 'poi',
    path: '/administrator/poi',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'poi',
    seo: { title: 'Poi', description: '' },
    privileges: [
      { label: 'View', value: 'view', description: 'View application menu', type: 'administrator' },
      { label: 'Create & Update', value: 'create_update', description: 'Create and update application menu', type: 'administrator' },
      { label: 'Delete', value: 'delete', description: 'Delete application menu', type: 'administrator' },
    ],
  },
  {
    id: 'akjss',
    idParent: '',
    display: 'Marker',
    name: 'marker',
    path: '/administrator/marker',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'marker',
    seo: { title: 'Marker', description: '' },
    privileges: [
      { label: 'View', value: 'view', description: 'View application menu', type: 'administrator' },
      { label: 'Create & Update', value: 'create_update', description: 'Create and update application menu', type: 'administrator' },
      { label: 'Delete', value: 'delete', description: 'Delete application menu', type: 'administrator' },
    ],
  },
  {
    id: 'asfac',
    idParent: '',
    display: 'Catalog',
    name: 'catalog',
    path: '/administrator/catalog',
    show: true,
    search: true,
    enabled: true,
    group: 'data',
    type: 'menu',
    tactical: true,
    icon: 'catalog',
    seo: { title: 'Catalog', description: '' },
    privileges: [
      { label: 'View', value: 'view', description: 'View application menu', type: 'administrator' },
      { label: 'Create & Update', value: 'create_update', description: 'Create and update application menu', type: 'administrator' },
      { label: 'Delete', value: 'delete', description: 'Delete application menu', type: 'administrator' },
    ],
  },
]

export const MANAGER_MENU: IMenu[] = [
  // group: organization
  {
    id: 'a7f3d',
    idParent: '',
    display: 'Organizations',
    name: 'organization',
    path: '/organization',
    show: true, search: true, enabled: true,
    group: 'organization', type: 'menu', icon: 'building',
    seo: { title: 'Organizations', description: '' },
    privileges: [
      { value: 'manage_settings', description: '', label: 'Manage organization settings' },
      { value: 'manage_subscription', description: '', label: 'Manage Subscription' },
      { value: 'update_general', description: '', label: 'Manage General Settings' },
      { value: 'manage_workspace', description: '', label: 'Manage Workspace' },
      { value: 'manage_personal_workspace', description: '', label: 'Manage Personal Workspace' },
      { value: 'manage_application', description: '', label: 'Manage Application' },
      { value: 'manage_visualization', description: '', label: 'Manage Visualization' },
    ],
  },
  { id: 'g1n2r', idParent: 'a7f3d', display: 'General', name: 'general', path: '/settings/organization/general', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'settings', seo: { title: 'Organization Setting', description: '' }, privileges: [{ value: 'view', description: 'General', label: 'View' }, { value: 'create_update', description: 'General', label: 'Create/edit' }] },
  { id: 'af23g', idParent: 'a7f3d', display: 'Workspace', name: 'workspace', path: '/settings/organization/workspace', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'workspaceOrg', seo: { title: 'Workspace', description: '' }, privileges: [{ value: 'view', description: 'General', label: 'View' }, { value: 'create_update', description: 'General', label: 'Create/edit' }] },
  { id: '12afs', idParent: 'a7f3d', display: 'Application', name: 'apps', path: '/settings/organization/apps', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'appOrg', seo: { title: 'Application', description: '' }, privileges: [{ value: 'view', description: 'General', label: 'View' }, { value: 'create_update', description: 'General', label: 'Create/edit' }] },
  { id: 'v63ro', idParent: 'a7f3d', display: 'Member', name: 'member', path: '/settings/organization/member-list', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'connectionGroup', seo: { title: 'Organization Member', description: '' }, privileges: [{ value: 'view', description: 'Member', label: 'View' }, { value: 'create_update', description: 'Member', label: 'Create/edit' }, { value: 'reset_password', description: 'Member', label: 'Reset Password' }, { value: 'blocked', description: 'Member', label: 'Blocked' }] },
  { id: 'e5h8j', idParent: 'a7f3d', display: 'Role', name: 'role', path: '/settings/organization/role-management', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'RoleManagement', seo: { title: 'Role', description: '' }, privileges: [{ value: 'view', description: 'Role', label: 'View' }, { value: 'create_update', description: 'Role', label: 'Create/edit' }, { value: 'delete', description: 'Role', label: 'Delete' }] },
  { id: 'k2l7m', idParent: 'a7f3d', display: 'Group', name: 'group', path: '/settings/organization/group-management', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'workspaceMember', seo: { title: 'Group', description: '' }, privileges: [{ value: 'view', description: 'Group', label: 'View' }, { value: 'create_update', description: 'Group', label: 'Create/edit' }, { value: 'delete', description: 'Group', label: 'Delete' }] },
  { id: '68knd', idParent: 'a7f3d', display: 'Client', name: 'client', path: '/settings/organization/client', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'connection', seo: { title: 'Organization Client', description: '' }, privileges: [{ value: 'view', description: 'Client', label: 'View' }, { value: 'create_update', description: 'Client', label: 'Create/edit' }, { value: 'delete', description: 'Client', label: 'Delete' }] },
  { id: 'c9d6f', idParent: 'a7f3d', display: 'Percolator', name: 'percolator', path: '/settings/organization/percolator', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'percolator', seo: { title: 'Percolator', description: '' }, privileges: [{ value: 'view', description: 'Percolator', label: 'View' }, { value: 'create_update', description: 'Percolator', label: 'Create/edit' }, { value: 'delete', description: 'Percolator', label: 'Delete' }] },
  { id: 'h7t9y', idParent: 'a7f3d', display: 'History', name: 'history', path: '/settings/organization/history', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'history', seo: { title: 'History', description: '' }, privileges: [{ value: 'view', description: 'History', label: 'View' }] },
  { id: '02no1', idParent: '', display: 'My Profile', name: 'myprofile', path: '/settings/profile', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'history', seo: { title: 'My Profile', description: '' }, privileges: null },

  // Plugins
  { id: 'xbzpn', idParent: '', display: 'Plugins', name: 'plugins', path: '/plugins', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: '', seo: { title: 'Plugins', description: '' }, privileges: [] },
  { id: 'kjunv', idParent: 'xbzpn', display: 'AI Assistant', name: 'ai-assistant', path: '/plugins/ai-assistant', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiAssistant', seo: { title: 'AI Assistant', description: '' }, privileges: [{ value: 'view', description: 'AI Assistant', label: 'View' }, { value: 'create_update', description: 'AI Assistant', label: 'Create/edit' }, { value: 'delete', description: 'AI Assistant', label: 'Delete' }] },
  { id: 'vpikf', idParent: 'xbzpn', display: 'Map', name: 'map', path: '/plugins/maps', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'maps', seo: { title: 'Map', description: '' }, privileges: [{ value: 'view', description: 'Map', label: 'View' }, { value: 'create_update', description: 'Map', label: 'Create/edit' }, { value: 'delete', description: 'Map', label: 'Delete' }] },
  { id: 'gbais', idParent: 'xbzpn', display: 'Network Graph', name: 'network', path: '/plugins/network', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'network', seo: { title: 'Network Graph', description: '' }, privileges: [{ value: 'view', description: 'Network', label: 'View' }, { value: 'create_update', description: 'Network', label: 'Create/edit' }, { value: 'delete', description: 'Network', label: 'Delete' }] },
  { id: 'sfdoh', idParent: 'xbzpn', display: 'Data Manager', name: 'data-manager', path: '/plugins/data-manager', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'dataManagement', seo: { title: 'Data Manager', description: '' }, privileges: [{ value: 'view', description: 'Data Manager', label: 'View' }, { value: 'create_update', description: 'Data Manager', label: 'Create/edit' }, { value: 'delete', description: 'Data Manager', label: 'Delete' }] },

  // Build
  { id: 'ryvow', idParent: '', display: 'Build', name: 'build', path: '/build', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: '', seo: { title: 'Build', description: '' }, privileges: [] },
  { id: 'eqmyi', idParent: 'ryvow', display: 'Connection', name: 'connection', path: '/build/connection', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'connection', seo: { title: 'Connection', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'olsqg', idParent: 'ryvow', display: 'Sources', name: 'sources', path: '/build/data-source', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'sources', seo: { title: 'Sources', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'cnrcl', idParent: 'ryvow', display: 'Query Catalog', name: 'query-catalog', path: '/build/query-catalog', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'queryCatalog', seo: { title: 'Query Catalog', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'ihuml', idParent: 'ryvow', display: 'API Gateway', name: 'api', path: '/build/api', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'apiGateway', seo: { title: 'API Gateway', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'gypan', idParent: 'ryvow', display: 'Icons', name: 'icons', path: '/build/icons', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'icons', seo: { title: 'Icons', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'bxtebq', idParent: 'ryvow', display: 'Color Palette', name: 'colorPalette', path: '/build/color-palette', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'colorPaletteIcon', seo: { title: 'Color Palette', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'uqgfg', idParent: 'ryvow', display: 'Topic Management', name: 'topic-management', path: '/build/topic-management', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'topic', seo: { title: 'Topic Management', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'pegtl', idParent: 'ryvow', display: 'Comparison', name: 'comparison', path: '/build/comparison', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'comparison', seo: { title: 'Comparison', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'bxteb', idParent: 'ryvow', display: 'Indicator', name: 'indicator', path: '/build/indicator', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'indicator', seo: { title: 'Indicator', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'ibdft', idParent: 'ryvow', display: 'Catalog Socmed Account', name: 'catalog-socmed-account', path: '/build/catalog-socmed-account', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'user', seo: { title: 'Catalog Socmed Account', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: '5dxob', idParent: 'ryvow', display: 'Hook Management', name: 'hook-management', path: '/build/hook-management', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'user', seo: { title: 'Hook Management', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },

  // Management Data
  { id: 'aksdj', idParent: '', display: 'Management Data', name: 'management-data', path: '/management/data', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'management-data', seo: { title: 'Management Data', description: '' }, privileges: [] },
  { id: 'otkde', idParent: 'aksdj', display: 'Computer Vision', name: 'cctv', path: '/management/data/cctv', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'cctv', seo: { title: 'Computer Vision', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },

  // AI Tools
  { id: 'dvfjb', idParent: '', display: 'AI Tools', name: 'ai-tools', path: '/ai', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: '', seo: { title: 'AI Tools', description: '' }, privileges: [] },
  { id: 'je87x', idParent: 'dvfjb', display: 'Stellar Client Config', name: 'stellar-client-onfig', path: '/ai/stellar-client-config', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiClientConfigIcon', seo: { title: 'Stellar Client Config', description: '' }, privileges: [{ value: 'view', description: 'AI Mode', label: 'View' }, { value: 'create_update', description: 'AI Mode', label: 'Create/edit' }, { value: 'delete', description: 'AI Mode', label: 'Delete' }] },
  { id: 'jelgx', idParent: 'dvfjb', display: 'AI Mode', name: 'ai-mode', path: '/ai/ai-mode', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiModeIcon', seo: { title: 'AI Mode', description: '' }, privileges: [{ value: 'view', description: 'AI Mode', label: 'View' }, { value: 'create_update', description: 'AI Mode', label: 'Create/edit' }, { value: 'delete', description: 'AI Mode', label: 'Delete' }] },
  { id: 'jegxw', idParent: 'dvfjb', display: 'Ai Tools & Extensions', name: 'assistant-features', path: '/ai/assistant-features', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'assistantFeatures', seo: { title: 'Ai Tools & Extensions', description: '' }, privileges: [{ value: 'view', description: 'Assistant Feature', label: 'View' }, { value: 'create_update', description: 'Assistant Feature', label: 'Create/edit' }, { value: 'delete', description: 'Assistant Feature', label: 'Delete' }] },
  { id: 'hzkvf', idParent: 'dvfjb', display: 'AI Style', name: 'ai-style', path: '/ai/ai-style', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiStyleIcon', seo: { title: 'AI Style', description: '' }, privileges: [{ value: 'view', description: 'AI Style', label: 'View' }, { value: 'create_update', description: 'AI Style', label: 'Create/edit' }, { value: 'delete', description: 'AI Style', label: 'Delete' }] },
  { id: 'tlhvh', idParent: 'dvfjb', display: 'AI Persona', name: 'persona', path: '/ai/persona', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'personaFeatures', seo: { title: 'AI Persona', description: '' }, privileges: [{ value: 'view', description: 'AI Persona', label: 'View' }, { value: 'create_update', description: 'AI Persona', label: 'Create/edit' }, { value: 'delete', description: 'AI Persona', label: 'Delete' }] },
  { id: 'kelgx', idParent: 'dvfjb', display: 'Database', name: 'database', path: '/ai/database', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiDatabaseIcon', seo: { title: 'Database', description: '' }, privileges: [{ value: 'view', description: 'AI Mode', label: 'View' }, { value: 'create_update', description: 'AI Mode', label: 'Create/edit' }, { value: 'delete', description: 'AI Mode', label: 'Delete' }] },
  { id: 'jlmnx', idParent: 'dvfjb', display: 'API Endpoint', name: 'api-endpoint', path: '/ai/api-endpoint', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'aiEndpointIcon', seo: { title: 'API Endpoint', description: '' }, privileges: [{ value: 'view', description: 'AI Mode', label: 'View' }, { value: 'create_update', description: 'AI Mode', label: 'Create/edit' }, { value: 'delete', description: 'AI Mode', label: 'Delete' }] },
  { id: 'csgsc', idParent: 'dvfjb', display: 'QnA Reporter', name: 'reporter', path: '/ai/reporter', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'reporter', seo: { title: 'QnA Reporter', description: '' }, privileges: [{ value: 'view', description: 'QNA Reporter', label: 'View' }, { value: 'create_update', description: 'QNA Reporter', label: 'Create/edit' }, { value: 'delete', description: 'QNA Reporter', label: 'Delete' }] },
  { id: 'nqavo', idParent: 'dvfjb', display: 'Feedback Manager', name: 'feedback-manager', path: '/ai/feedback-manager', show: true, search: true, enabled: true, group: 'organization', type: 'menu', icon: 'feedbackManager', seo: { title: 'Feedback Manager', description: '' }, privileges: [{ value: 'view', description: 'Feedback Manager', label: 'View' }, { value: 'approve', description: 'Feedback Manager', label: 'Approve' }, { value: 'reject', description: 'Feedback Manager', label: 'Reject' }, { value: 'delete', description: 'Feedback Manager', label: 'Delete' }] },

  // group: workspace
  { id: 'nonca1', idParent: '', display: 'Workspaces', name: 'workspace', path: '/workspace/members', show: true, search: true, enabled: true, group: 'workspace', type: 'menu', icon: 'workspaceMember', seo: { title: 'Workspaces', description: '' }, privileges: null },
  { id: 'nonca', idParent: '', display: 'Workspaces Members', name: 'workspaceSetting', path: '/workspace/members', show: true, search: true, enabled: true, group: 'workspace', type: 'menu', icon: 'workspaceMember', seo: { title: 'Workspaces Members', description: '' }, privileges: null },
  { id: 'ygxrt', idParent: '', display: 'Application', name: 'application', path: '/apps', show: true, search: true, enabled: true, group: 'workspace', type: 'menu', icon: 'apps', seo: { title: 'Application', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },
  { id: 'rdtzv', idParent: '', display: 'Visualization', name: 'visualization', path: '/visualization', show: true, search: true, enabled: true, group: 'workspace', type: 'menu', icon: '', seo: { title: 'Visualization', description: '' }, privileges: [{ value: 'view', description: '', label: 'View' }, { value: 'create_update', description: '', label: 'Create/edit' }, { value: 'delete', description: '', label: 'Delete' }] },

  // group: application
  {
    id: '4om4y',
    idParent: '',
    display: 'Applications',
    name: 'apps',
    path: '/apps',
    show: true, search: true, enabled: true,
    group: 'application', type: 'menu', icon: '',
    seo: { title: 'Applications', description: '' },
    privileges: [
      { value: 'preview_applications', description: '', label: 'Preview Applications' },
      { value: 'create_update', description: '', label: 'Create/Edit Application' },
      { value: 'delete', description: '', label: 'Application Delete' },
      { value: 'manage_deployment', description: '', label: 'Manage Deployment' },
      { value: 'build_clean', description: '', label: 'Build Clean' },
      { value: 'manage_application_settings', description: '', label: 'Manage Application Setttings' },
      { value: 'manage_application_access', description: '', label: 'Manage Application Access' },
    ],
  },
]

export const ALL_MENUS = () => [...ADMINISTRATOR_MENU, ...MANAGER_MENU]
```

## ID Quick Reference

### ADMINISTRATOR_MENU — Top-level (idParent: '')
| id | display | path |
|----|---------|------|
| `vgoif` | Licenses | `/about/licences` |
| `qeuln` | Administrator | `/administrator` |
| `officer` | Officer | `/administrator/officer` |
| `a62da` | Devices | `/administrator/device` |
| `offender-registry` | Offender Registry | `/administrator/offender-registry` |
| `program-assignment` | Program Assignment | `/administrator/program-assignment` |
| `aga7js` | Team | `/administrator/team` |
| `hs45k2` | Member | `/administrator/member` |
| `xkqwe` | Case Type | `/administrator/case-type` |
| `7hsda` | Poi | `/administrator/poi` |
| `akjss` | Marker | `/administrator/marker` |
| `asfac` | Catalog | `/administrator/catalog` |

### ADMINISTRATOR_MENU — Children of `qeuln`
| id | display | path |
|----|---------|------|
| `ne5zz` | Topic | `/administrator/topic` |
| `ljshed` | Account Management | `/administrator/sc-account` |
| `2gg7b` | Topic Comparison | `/administrator/topic-comparison` |
| `bq2as` | Indicator | `/administrator/indicator` |
| `bd5ks` | Survey Management | `/administrator/survey-management` |
| `4sbm5a` | User | `/administrator/user` |
| `4sbm5` | User Activity | `/administrator/user-activity` |
| `znhzx` | Role | `/administrator/role` |
| `36uhy` | Group | `/administrator/group` |
| `rjer3` | Connection | `/administrator/connection` |
| `ns306` | Connection Group | `/administrator/connection-group` |
| `c7eic` | Permission | `/administrator/permission` |
| `seypi` | Workspace | `/administrator/workspace` |
| `hckwq` | Workspace Settings | `/administrator/workspace-settings` |
| `joskkeq` | Organization | `/administrator/organization` |
| `joskke` | Organization Member | `/administrator/organization-member` |
| `xdvad` | System Settings | `/administrator/system-settings` |

### MANAGER_MENU — Top-level Groups
| id | display | group |
|----|---------|-------|
| `a7f3d` | Organizations | organization |
| `02no1` | My Profile | organization |
| `xbzpn` | Plugins | organization |
| `ryvow` | Build | organization |
| `aksdj` | Management Data | organization |
| `dvfjb` | AI Tools | organization |
| `nonca1` | Workspaces | workspace |
| `nonca` | Workspaces Members | workspace |
| `ygxrt` | Application | workspace |
| `rdtzv` | Visualization | workspace |
| `4om4y` | Applications | application |
