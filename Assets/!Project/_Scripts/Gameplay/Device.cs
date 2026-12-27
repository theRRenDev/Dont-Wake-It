using UnityEngine;

// Tells which device a desk button runs.
public class Device : MonoBehaviour
{
    [SerializeField] private DeviceType type;
    public DeviceType Type => type;
}
