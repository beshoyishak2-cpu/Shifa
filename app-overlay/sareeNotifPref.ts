// 511: تفضيل الإشعارات — المصدر الحقيقي هو profiles.notifications_enabled،
// ونسخة محلية عشان التطبيق يفلتر الإشعارات وهو لسه بيفتح قبل ما يقرا البروفايل.
const KEY = 'shifa:notif-pref';

export const notifPrefOn = (): boolean => {
  try { return localStorage.getItem(KEY) !== 'off'; } catch { return true; }
};

export const setNotifPref = (on: boolean): void => {
  try { localStorage.setItem(KEY, on ? 'on' : 'off'); } catch { /* المتصفح مش مدعوم */ }
};
