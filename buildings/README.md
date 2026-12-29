# المباني

96 نموذجًا أصليًا مولّدًا بالكود: 16 نوعًا × 6 مناطق. صيغة GLB، والخامات مدمجة بدقة 512.

المسار: `models/<المنطقة>/<النوع>.glb`

الأنواع: house، temple، palace، city_wall، inn، shop، blacksmith، barracks، library، watchtower، windmill، well، market_stall، bridge، shrine، monument.

![](preview_main.png)
![](preview_1.png)
![](preview_2.png)

## ملاحظات
- هياكل خارجية فقط: بلا داخل ولا تصادم (collision) ولا أبواب تُفتح. لم تُجرَّب في Godot.
- صور المعاينة تعرض عينة من الأنواع والمناطق، لا كلها.
- الخامات بدقة 1024 في فرع `elarion` من المستودع الرئيسي. لإعادة التوليد:
  `python3 tools/make_buildings.py <مجلد الخامات> models`
