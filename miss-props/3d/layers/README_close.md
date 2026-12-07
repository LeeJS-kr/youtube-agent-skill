# 손 클로즈업 컷 (2026-12-07, 배경 새 배치 기준)

파일: `*_cut1_close_stand`, `*_cut5_close_stand`, `*_cut6_wide_stand`, `*_cut7_close_stand`, `*_cut2_close_sit`, `*_cut3_close_sit`
- `plates/plate_*`(빈 방)와 canny, `layers/ref_*`(165cm 마네킹, `.json`에 손 위치 px), `preview_*`(Miss 없이 합친 모습)

합성 순서: plate → lamp_light(더하기/screen 아님 add) → shadow → props_static → Miss → props_dyn
- 손에 든 서류·도장(props_dyn)은 Miss 위에 올린 뒤, 서류/도장을 감싼 손가락만 다시 마스크로 위에 꺼냅니다.
- cut6: 들고 가는 상자(props_dyn)는 Miss **아래**에 놓습니다(뒷모습이라 몸에 가려짐).
- cut7: 스탠드가 꺼져 있어 lamp_light 파일이 없습니다.
- 예전 `cut1`~`cut7` 레이어는 이전 배치이므로 쓰지 않습니다.
