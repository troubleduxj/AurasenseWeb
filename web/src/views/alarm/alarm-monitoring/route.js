export default {
  name: 'AlarmMonitoring',
  path: '/alarm/monitoring',
  component: () => import('./index.vue'),
  meta: {
    title: '系统监控',
    icon: 'material-symbols:monitor-heart-outline',
    order: 5,
  },
};

