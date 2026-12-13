function DotifyAvatarMenu({ avatar, onSocial }) {
  const userId = vr(state => state.user?.id);
  const { currentLanguage, t } = S();
  if (userId == null || userId === "") return avatar;

  const language = currentLanguage?.split("-")[0];
  const label = { ru: "Мой профиль", uk: "Мій профіль" }[language] ?? "My profile";
  const openProfile = () => {
    to.getState().close();
    Os(ai.profile(String(userId)));
  };

  return Wn.jsxs(Pf, {
    modal: false,
    children: [
      Wn.jsx(zf, { asChild: true, children: Bn.cloneElement(avatar, { onClick: undefined }) }),
      Wn.jsxs(Af, {
        align: "end",
        sideOffset: 8,
        children: [
          Wn.jsxs(Rf, {
            onSelect: openProfile,
            children: [Wn.jsx(Cn, { weight: "Linear", "aria-hidden": true }), label]
          }),
          Wn.jsxs(Rf, {
            onSelect: onSocial,
            children: [Wn.jsx(zn, { weight: "Broken", "aria-hidden": true }), t("common.tabs.social")]
          })
        ]
      })
    ]
  });
}
