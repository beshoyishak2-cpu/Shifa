-- 524: عمود إخفاء لقسم الرئيسية — إضافة عمود بس.
-- مفيش أي تعديل على صفوف موجودة ولا حذف: كل الأقسام الحالية تفضل ظاهرة ومتاحة زي ما هي
-- (is_hidden = false افتراضيًا). «مخفي» معناها القسم مش بيظهر في الرئيسية خالص.
alter table public.saree_home_sections
  add column if not exists is_hidden boolean not null default false;

comment on column public.saree_home_sections.is_hidden is 'القسم مخفي من رئيسية العميل (مش بيتعرض ولا بيتفتح)';
