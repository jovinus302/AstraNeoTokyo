"""Create the six Niagara systems using the native editor entry point."""


def build(u):
    assert u.AstraArt.make_weather(), "Niagara system generation failed"
    for label in ("Drops", "Sheet", "Mist", "Impact", "Runoff", "Vapour"):
        asset = u.EditorAssetLibrary.load_asset("/Game/Astra/Weather/NS_"+label)
        assert isinstance(asset, u.NiagaraSystem), label
