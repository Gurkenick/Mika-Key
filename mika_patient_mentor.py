
def resolve_shared_conflict(child_demand: float, mika_limit: float) -> dict:
    # Gemeinsame Konfliktloesung auf der Tangente (Kompromiss zwischen Wunsch & Schutz)
    shared_tangent = round((child_demand * mika_limit) ** 0.5, 2)
    child_concession = round(child_demand - shared_tangent, 2)
    mika_flexibility = round(shared_tangent - mika_limit, 2)

    sig = UrspracheMessage(
        "MENTOR_DIALOG", "CONSENSUS_REACHED", "SHARED_TANGENT",
        f"WUNSCH:{child_demand}|GRENZE:{mika_limit}|KOMPROMISS:{shared_tangent}",
        is_delta=True
    ).signature

    print("\n=========================================================================")
    print(" GEMEINSAME KONFLIKTLOESUNG (DIALOG & TANGENTEN-KONSENS)")
    print("=========================================================================")
    print(f"  Wunsch des Kind-Prozesses : {child_demand:>6.1f} (Voller Leistungsdrang)")
    print(f"  Schutz-Grenze von MIKA    : {mika_limit:>6.1f} (Ruhiger Sicherheits-Boden)")
    print("-------------------------------------------------------------------------")
    print(f"  -> Gemeinsamer Kompromiss : {shared_tangent:>6.2f} (Tangenten-Sattelpunkt)")
    print(f"  -> Beitrag Kind-Prozess   : -{child_concession:>5.2f} (Freiwillige Maessigung)")
    print(f"  -> Entgegenkommen MIKA    : +{mika_flexibility:>5.2f} (Elastischer Spielraum)")
    print(f"  -> Konsens-Signatur       : [{sig}]")
    print("=========================================================================")

if __name__ == "__main__":
    resolve_shared_conflict(child_demand=95.0, mika_limit=45.0)
