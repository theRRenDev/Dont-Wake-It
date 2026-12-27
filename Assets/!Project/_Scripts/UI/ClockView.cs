using UnityEngine;
using TMPro;

// Shows the remaining time on the wall clock.
public class ClockView : MonoBehaviour
{
    [SerializeField] private GameManager gameManager;
    [SerializeField] private TMP_Text clockText;

    private void Awake()
    {
        if (gameManager == null || clockText == null)
        {
            Debug.LogError("GameManager or ClockText is missing!");
            enabled = false;
        }
    }

    private void Update()
    {
        int seconds = Mathf.CeilToInt(gameManager.RemainingTime);

        float minutes = seconds / 60;
        float remainingSeconds = seconds % 60;

        clockText.SetText("{0:00}:{1:00}", minutes, remainingSeconds);
    }
}
