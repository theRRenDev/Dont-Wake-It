using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;

// Lets the player quit at any time and restart after an ending.
public class SessionControls : MonoBehaviour
{
    [SerializeField] private EndingDirector endingDirector;
    [SerializeField] private InputActionReference restartAction;
    [SerializeField] private InputActionReference quitAction;
    [SerializeField] private TMP_Text hintText;

    private void Awake()
    {
        if (endingDirector == null || restartAction == null || quitAction == null || hintText == null)
        {
            Debug.LogError("A required reference is not assigned.", this);
            enabled = false;
            return;
        }

        hintText.enabled = false;
        if (!Debug.isDebugBuild) Debug.unityLogger.filterLogType = LogType.Warning;
    }

    private void Update()
    {
        if (quitAction.action.WasPressedThisFrame()) Application.Quit();
        if (!endingDirector.IsFinished) return;

        hintText.enabled = true;
        if (restartAction.action.WasPressedThisFrame())
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
    }
}
