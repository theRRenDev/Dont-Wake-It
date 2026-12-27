using UnityEngine;

// Starts the round when the player presses it.
public class StartButton : MonoBehaviour
{
    [SerializeField] private GameManager gameManager;
    [SerializeField] private Transform buttonCap;
    [Tooltip("How far the button sinks, in meters.")]
    [SerializeField, Min(0f)] private float pressDepth = 0.03f;
    [SerializeField] private AudioSource clickSource;

    private void Awake()
    {
        if (gameManager == null || buttonCap == null || clickSource == null) Debug.LogError("A required reference is not assigned.", this);
    }

    public void Press()
    {
        if (gameManager == null || buttonCap == null || clickSource == null) return;
        if (gameManager.State != GameState.WaitingToStart) return;

        clickSource.Play();
        gameManager.StartRound();
        buttonCap.localPosition += Vector3.down * pressDepth;
    }
}
